# Shared Expenses: Evidence, Patterns and Opportunity Hypotheses

*A traceable research report on what public evidence says about settling shared expenses within seven days*

- **Research objective:** Increase the percentage of shared expenses fully settled within seven days.
- **Generated:** 2026-12-24T06:14:06+00:00
- **Evidence base at generation:** 66 evidence items · 28 public sources · 44 discussions · 65 support units · 0 human-validated items
- **Engine mode:** Deterministic rule-based analyzer (inspectable; optional validated LLM refinement not configured)

**Content-type legend**

- **Direct evidence** — Verbatim quotes or counts that can be traced to evidence IDs and public source URLs. Quotes are never edited; counts describe the loaded corpus only.
- **AI interpretation** — Rule-based synthesis produced by the engine (theme patterns, timing interpretations, landscape summary). Plausible, inspectable, and not a validated causal claim.
- **Unvalidated hypothesis** — Opportunity statements, analyst-assigned scores, assumptions and proposed experiments. These must be tested with users before being treated as true.
- **Method / definition** — How the study and engine operate: scope, category definitions, counting rules, constraints and limitations.

---

## 1. Executive Summary

**[Method / definition]** This report answers one business question: **Increase the percentage of shared expenses fully settled within seven days.** It summarises what a public, traceable evidence base says about how shared expenses are split, tracked, chased and settled across apps, payment rails, informal coordination channels and manual workarounds — and it separates what the evidence shows from what the engine infers and what remains an untested hypothesis.

> **Evidence base at a glance**
> 66 evidence items from 28 public sources and 44 distinct discussions reduce to 65 support units (65 evidence items are flagged as confirmed independent experiences; 45 support units are first-hand). 0 items have been human-validated in Mode 5. Timing is classifiable for 21.2% of evidence items (21.5% of support units); the rest stays honestly unclear.

- **[AI interpretation]** The best-supported problem themes in the loaded corpus are: Product friction (22 support units from 13 sources, strength: strong (descriptive)); Convenience and fewer transfers (21 support units from 15 sources, strength: strong (descriptive)); Social discomfort (10 support units from 7 sources, strength: strong (descriptive)). Theme support counts distinct discussions, so one long thread does not inflate the ranking. _(evidence: E003, E004, E007, E008, E009, E010, E012, E013, E014, E015, E016, E018, E019, E020, E030, E031, E032 | sources: S001 (https://news.ycombinator.com/item?id=9785083); S002 (https://news.ycombinator.com/item?id=20755844); S003 (https://news.ycombinator.com/item?id=14425403); S005 (https://news.ycombinator.com/item?id=5339688); S006 (https://news.ycombinator.com/item?id=7666501); S201 (https://apps.apple.com/us/app/splitwise/id458023433))_
- **[Direct evidence]** Only 14 of 66 evidence items (21.2%) state a usable settlement timing (within 7 days: 3, after 7 days: 2, periodic by design: 9, unclear: 52). 2 support unit(s) describe settlement after seven days and 0 describe 0–1 day settlement. This is a description of what people chose to write about, not a settlement rate for any market. _(evidence: E019, E025, E032, E033, E049, E051, E052, E053 | sources: S005 (https://news.ycombinator.com/item?id=5339688); S007 (https://news.ycombinator.com/item?id=14833269); S101 (https://www.reddit.com/r/AskIndia/comments/1g8msmf/few_friends_havent_paid_and_cleared_their/); S102 (https://www.reddit.com/r/ynab/comments/oga0dp/venmosplitwise_transactions_driving_me_crazy/); S103 (https://www.reddit.com/r/roommates/comments/1lni3v1/splitwise_is_driving_me_insane_-_anyone_else/); S104 (https://www.reddit.com/r/Frugal/comments/q65xv8/for_those_of_you_with_roommates_how_do_you_manage/); S201 (https://apps.apple.com/us/app/splitwise/id458023433))_
- **[AI interpretation]** No evidence item in the loaded corpus states a 0–1 day settlement. This is an evidence gap: whether fast settlement is rare or simply rarely written about is unknown from public feedback.
- **[Unvalidated hypothesis]** The three highest-priority opportunity hypotheses are: Make the hand-off from recorded expense to settled money legible (index 97.0, confidence 5/5); Make batching a deliberate choice rather than a hidden delay (index 85.0, confidence 5/5); Make the shared record verifiable without detective work (index 84.0, confidence 4/5). These are unvalidated hypotheses scored with analyst-assigned weights, not feature recommendations. _(evidence: E005, E008, E009, E010, E012, E014, E015, E016, E030, E042, E043, E046 | sources: S001 (https://news.ycombinator.com/item?id=9785083); S002 (https://news.ycombinator.com/item?id=20755844); S003 (https://news.ycombinator.com/item?id=14425403); S201 (https://apps.apple.com/us/app/splitwise/id458023433); S204 (https://apps.apple.com/us/app/tricount-split-settle-bills/id349866256); S205 (https://apps.apple.com/us/app/settle-up-group-expenses/id737534985))_
- **[Direct evidence]** On the 22-example human-labelled benchmark the deterministic engine agrees with timing labels on 22/22 items (100.0%), evidence type on 22/22 and theme sets on 22/22. The benchmark is small, single-labelled and was inspected while rules were revised, so this is a development-set result (an upper bound), not unbiased generalisation.

> **What this report does not claim**
> It does not claim that public feedback represents the whole market, that late repayment means unwillingness to pay, that the themes caused delays, or that any opportunity has been proven to work. It does not recommend automated debtor reminders or nudges, monetary incentives or gamification, changes to UPI or payment mechanisms, or exposure of personal financial information.

## 2. Research Objective, Scope & Method

**Objective.** Increase the percentage of shared expenses fully settled within seven days. The engine is a discovery aid: it converts heterogeneous public feedback into inspectable evidence records, finds associations, and formulates testable opportunities. It does not measure the market directly.

*[Method / definition]*

- How, and how quickly, do shared expenses actually get fully settled across apps, payment rails, informal channels and manual tracking?
- Which frictions, norms and behaviours accompany settlement inside seven days versus beyond seven days?
- Which parts of the ecosystem (apps, UPI/bank rails, WhatsApp, cash, spreadsheets, manual norms) and which relationship segments appear in public evidence, and which are missing?
- Which product-controllable opportunities are worth testing first under the fixed constraints?
- How reliably does the AI engine classify settlement timing, evidence type and behavioural themes — and where does it fail?

**Scope**

| In scope | Out of scope |
| --- | --- |
| Apps (Splitwise, Tricount, Settle Up, Venmo, Cash App and others as mentioned); payment rails and instruments (UPI, bank transfer, cash, card, cheque); coordination channels (WhatsApp, email, group chat, calls); manual tracking (spreadsheets, paper, turn-taking); relationship segments (friends, roommates, couples, families, colleagues, travel groups) | Private or logged-in sources; personal financial information; automated debtor reminders or nudges; monetary incentives, rewards or gamification; changes to UPI or payment mechanisms; debtor-shaming features |

_Only public, non-authenticated sources are ingested. Author handles are irreversibly hashed; raw handles are never stored._

**The seven modes and where they live in the engine**

| Mode | What it does | Module / surface |
| --- | --- | --- |
| 1. Evidence ingestion | Single public comment or review with a required traceability URL; deduplication; handles hashed. The engine API also supports batch, spreadsheet and guarded public-URL ingestion. | engine/ingestion.py · Mode 1 screen (#/ingest) |
| 2. Classification | Deterministic rule-based extraction of timing, evidence type, themes, role, segment, reasons, workarounds and methods; optional validated LLM refinement. The Mode 2 screen lists every item with filters and the quoted basis for each label. | engine/analyzer.py, engine/llm.py · Mode 2 screen (#/classify) |
| 3. Pattern discovery | Theme patterns, outcome patterns, contradictions, ecosystem landscape and segment coverage; support units counted per discussion. | engine/patterns.py · Mode 3 screen (#/patterns) |
| 4. Opportunity analysis | Nine hypothesis statements scored on support, impact, relevance, evidence quality and influenceability, with constraint checks and experiments. | engine/opportunities.py · Mode 4 screen (#/opportunities) |
| 5. Evidence validation | Human review edits final labels while preserving the automatic analysis in auto_json; reset restores auto labels. | engine/db.py · Mode 5 screen (#/validate) |
| 6. AI quality evaluation | The Mode 6 screen shows the frozen deterministic analyzer scored against the author-confirmed 22-item golden set (agreement, partial, disagreement, corrected outputs). The engine API separately runs the bundled benchmark and custom labelled sets in an isolated in-memory database. | engine/evaluation.py · Mode 6 screen (#/quality) |
| 7. Research reporting | Eight-section report plus source and evidence appendices with content-type labels and traceable URLs; JSON and shareable Markdown. | engine/report.py · Mode 7 screen (#/report) |

**Settlement-timing operationalisation (defined before labelling)**

| Category | Definition |
| --- | --- |
| Fast (0–1 day) | Repayment observed same day, immediately, or the next day (0–1 days). |
| Within 7 days | Repayment observed within 2–7 days inclusive. |
| After 7 days | Repayment or non-payment reported at 8 days or later. |
| Periodic by design | A recurring settlement rhythm (for example monthly or every payday) is described as intentional. |
| Unclear | No settlement duration is stated, the statement spans the 7-day boundary, or the timing refers to something else (for example data entry or a reminder). |

_Timing is extracted only when the stated duration refers to money moving between people or out of the product. Ranges that cross seven days, recording/entry limits, reminder or email cadence, and hypothetical open-ended ranges stay unclear. Payout, withdrawal and refund delays are classified by the stated delay itself without implying that a debtor was late._

> **Support-counting rule**
> Support counts distinct discussions by default. Inside one discussion, comments count individually only when independent_experience is confirmed (distinct first-hand experiences); otherwise the discussion contributes at most one unit. Multiple comments in one thread are never treated as independent users by default. Confirmed independent experiences: each item marked independent_experience=true counts as one unit within its discussion. Never counted as independent: unconfirmed or duplicate comments in the same discussion.

*[Method / definition]*

- Hypotheses are never presented as facts: findings carry content-type labels, and reasons for delays are reported only as explicit, verbatim causal clauses.
- Multiple comments in one discussion are not counted as independent users unless a coder confirms independent first-hand experience.
- Public feedback is a convenience sample and is never used to estimate market settlement rates.
- LLM refinement (when configured) is treated as an untrusted proposal: enums are validated, timing changes require verbatim quoted evidence, and any failed check falls back to the deterministic result.

## 3. Evidence Base & Source Ledger

**[Method / definition]** The loaded evidence base contains 66 evidence items from 28 sources and 44 distinct discussions. It is a curated convenience sample of public feedback, assembled to map the ecosystem and generate hypotheses — not a representative survey. Selection favoured threads and reviews that describe concrete settlement, tracking or coordination behaviour, which means complaint-heavy app-store reviews and discussion-prone forum threads are over-represented relative to quiet, uneventful settlements.

**Sources and evidence by platform**

| Platform | Sources | Evidence items | Support units | First-hand units | Share of evidence |
| --- | --- | --- | --- | --- | --- |
| Hacker News | 10 | 28 | 27 | 20 | 42.4 |
| Reddit · r/roommates | 2 | 3 | 3 | 3 | 4.5 |
| Apple App Store · Settle Up (US) | 1 | 2 | 2 | 2 | 3.0 |
| Apple App Store · Splitwise (India) | 1 | 3 | 3 | 2 | 4.5 |
| Apple App Store · Splitwise (UK) | 1 | 1 | 1 | 0 | 1.5 |
| Apple App Store · Splitwise (US) | 1 | 8 | 8 | 7 | 12.1 |
| Apple App Store · Tricount (US) | 1 | 5 | 5 | 4 | 7.6 |
| Prototypr | 1 | 2 | 2 | 0 | 3.0 |
| Reddit · r/AskIndia | 1 | 3 | 3 | 1 | 4.5 |
| Reddit · r/CanadaPersonalFinance | 1 | 1 | 1 | 1 | 1.5 |
| Reddit · r/Chennai | 1 | 3 | 3 | 1 | 4.5 |
| Reddit · r/Frugal | 1 | 1 | 1 | 1 | 1.5 |
| Reddit · r/UKPersonalFinance | 1 | 1 | 1 | 0 | 1.5 |
| Reddit · r/budget | 1 | 1 | 1 | 1 | 1.5 |
| Reddit · r/copilotmoney | 1 | 1 | 1 | 1 | 1.5 |
| Reddit · r/ynab | 1 | 1 | 1 | 1 | 1.5 |
| Splitwise Blog | 1 | 1 | 1 | 0 | 1.5 |
| Splitwise Help Center | 1 | 1 | 1 | 0 | 1.5 |

_Platforms are recorded on the source. Hacker News and app-store reviews were retrieved through public APIs/RSS; Reddit items are curated public excerpts._

**Evidence types and how each is treated**

| Evidence type | Items | Share | How it is used |
| --- | --- | --- | --- |
| First-hand experience | 45 | 68.2% | Counts as a first-hand support unit when it represents a distinct experience. |
| Opinion | 8 | 12.1% | Evaluations without a personal experience event; kept for context and critique. |
| Advice | 7 | 10.6% | Suggestions and norms; useful for workarounds, never counted as observed settlement behaviour. |
| Product documentation | 3 | 4.5% | Product statements; context only, never a user's settlement timing. |
| Secondary research | 2 | 3.0% | Published case study or research; context only, never counted as a user in this corpus. |
| Commenter / second-hand experience | 1 | 1.5% | Third-person or second-hand observation; counts as a support unit but not as first-hand evidence. |

**Relationship segments (support units)**

| Segment | Support units | Share | Example evidence IDs |
| --- | --- | --- | --- |
| Not stated | 23 | 35.4% | E003, E006, E008, E014, E025, E027 … (+17) |
| Friends | 15 | 23.1% | E009, E013, E016, E021, E022, E023 … (+9) |
| Roommates / housemates | 10 | 15.4% | E005, E010, E012, E018, E019, E020 … (+4) |
| Travel groups | 9 | 13.8% | E015, E029, E030, E031, E040, E046 … (+3) |
| Colleagues / workplace | 4 | 6.2% | E001, E004, E007, E011 |
| Families | 2 | 3.1% | E017, E036 |
| Couples / partners | 2 | 3.1% | E055, E056 |

_Segment is assigned from explicit cues (roommate, partner, colleague, trip, etc.); many items mention more than one context or none. 'Not stated' is not a segment._

*[AI interpretation]*

- No evidence in the loaded corpus falls in these timing categories: fast (0–1 day). Treat them as evidence gaps, not as proof that the outcome is rare.
- Channel and language bias: the bundled corpus is English-language and skewed towards Hacker News discussions, US/UK/India app-store reviews for expense-splitting apps, and curated Reddit excerpts. Quiet, routine, non-complaining groups and private chat coordination are structurally under-represented.

**[Method / definition]** Full provenance for all 28 sources is in Appendix A; every evidence item is listed in Appendix B. Each finding elsewhere in this report links back to those IDs and URLs.

## 4. Ecosystem & Method Landscape

**[Method / definition]** Methods are counted per evidence item: one item can mention several apps, rails, coordination channels or manual tools. Across the loaded corpus there are 93 method mentions from 66 evidence items. This is a mention map of what public commenters talk about, not a market-share or usage estimate; absence of a method is not evidence of low use.

**Methods mentioned, by ecosystem group**

| Group | Method / tool | Evidence items | Example evidence IDs | Source IDs |
| --- | --- | --- | --- | --- |
| Expense / payment apps | Splitwise | 26 | E012, E013, E014, E015, E017, E020 … (+20) | S001, S002, S004, S006, S007, S008, S101, S102, S103, S104, S105, S107, S108, S109, S110, S201, S203, S204 |
| Expense / payment apps | Venmo | 9 | E006, E009, E013, E015, E031, E033 … (+3) | S001, S002, S102, S103, S201, S204 |
| Expense / payment apps | PayPal | 3 | E001, E023, E031 | S001, S007, S201 |
| Expense / payment apps | Google Pay / GPay | 2 | E001, E037 | S001, S202 |
| Expense / payment apps | Tricount | 2 | E041, E045 | S204 |
| Expense / payment apps | Copilot Money | 1 | E056 | S107 |
| Expense / payment apps | Paytm | 1 | E023 | S007 |
| Expense / payment apps | PhonePe | 1 | E037 | S202 |
| Expense / payment apps | Settle Up | 1 | E014 | S002 |
| Expense / payment apps | Splitwise Pay | 1 | E033 | S201 |
| Expense / payment apps | Walnut | 1 | E023 | S007 |
| Expense / payment apps | YNAB | 1 | E051 | S102 |
| Payment rails & instruments | Cash | 11 | E001, E002, E004, E005, E011, E018 … (+5) | S001, S005, S006, S007, S204, S401 |
| Payment rails & instruments | Card | 4 | E016, E017, E031, E038 | S003, S004, S201, S202 |
| Payment rails & instruments | UPI | 2 | E038, E039 | S202 |
| Payment rails & instruments | Cheque | 1 | E019 | S005 |
| Coordination channels | Email | 9 | E004, E006, E007, E012, E022, E048 … (+3) | S001, S006, S101, S105, S302, S401 |
| Coordination channels | WhatsApp | 2 | E037, E050 | S101, S202 |
| Coordination channels | Phone call | 1 | E037 | S202 |
| Manual tracking & norms | Spreadsheet | 4 | E005, E006, E017, E046 | S001, S004, S205 |
| Manual tracking & norms | Google Sheets | 3 | E006, E017, E057 | S001, S004, S108 |
| Manual tracking & norms | Paper / post-it notes | 3 | E018, E036, E053 | S005, S104, S201 |
| Manual tracking & norms | Taking turns paying | 2 | E004, E008 | S001 |
| Manual tracking & norms | Excel | 1 | E055 | S106 |
| Manual tracking & norms | Trello | 1 | E003 | S001 |

_Counts are evidence items mentioning the method at least once. Some methods are counted from generic words (for example 'cash', 'email', 'spreadsheet') and may include non-settlement uses._

- **[AI interpretation]** Expense / payment apps: most-mentioned is Splitwise (26 evidence item(s)). _(evidence: E012, E013, E014, E015, E017, E020 | sources: S001 (https://news.ycombinator.com/item?id=9785083); S002 (https://news.ycombinator.com/item?id=20755844); S004 (https://news.ycombinator.com/item?id=46264491); S006 (https://news.ycombinator.com/item?id=7666501))_
- **[AI interpretation]** Payment rails & instruments: most-mentioned is Cash (11 evidence item(s)). _(evidence: E001, E002, E004, E005, E011, E018 | sources: S001 (https://news.ycombinator.com/item?id=9785083); S005 (https://news.ycombinator.com/item?id=5339688))_
- **[AI interpretation]** Coordination channels: most-mentioned is Email (9 evidence item(s)). _(evidence: E004, E006, E007, E012, E022, E048 | sources: S001 (https://news.ycombinator.com/item?id=9785083); S006 (https://news.ycombinator.com/item?id=7666501); S101 (https://www.reddit.com/r/AskIndia/comments/1g8msmf/few_friends_havent_paid_and_cleared_their/))_
- **[AI interpretation]** Manual tracking & norms: most-mentioned is Spreadsheet (4 evidence item(s)). _(evidence: E005, E006, E017, E046 | sources: S001 (https://news.ycombinator.com/item?id=9785083); S004 (https://news.ycombinator.com/item?id=46264491); S205 (https://apps.apple.com/us/app/settle-up-group-expenses/id737534985))_

**[AI interpretation]** Methods in the engine's taxonomy that the loaded corpus never mentions: Expense / payment apps: Splid, Splitkaro, Cash App, Square Cash, Revolut, Zelle, bunq, Facebook Pay; Payment rails & instruments: Bank transfer / e-transfer, Apple Pay, PayID / instant bank payment; Coordination channels: Group chat, Text message. These are explicit research gaps — for example, an Indian UPI-first context needs primary research rather than inference from US/UK app-store complaints — not evidence that these methods are unused.

> **Reading the landscape correctly**
> The corpus shows which tools and channels people complain about or recommend in public. It does not show which methods settle fastest. For instance, Venmo, Splitwise and spreadsheets appear often because they are widely discussed, not because they are faster or slower. Linking methods to settlement outcomes requires the timing-labelled subset, which is small in every public sample.

## 5. Behavioural Themes & Pattern Analysis

**[Method / definition]** Theme patterns group evidence by the problem it explicitly reports. They are sorted by support units (distinct discussions, or confirmed independent experiences within a discussion) and then by item count. The story names and interpretations are AI interpretations synthesised from coded evidence; every quote is verbatim and traceable.

**Theme pattern summary**

| Rank | Theme | Pattern story | Support units | First-hand units | Sources | Evidence strength | Timing mix (support units) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Product friction | The path from recorded expense to settled money breaks | 22 | 17 | 13 | Strong (descriptive) | Within 7 days: 2; After 7 days: 2; Periodic by design: 1; Unclear: 17 |
| 2 | Convenience and fewer transfers | Small balances are batched, netted or absorbed | 21 | 15 | 15 | Strong (descriptive) | Within 7 days: 1; After 7 days: 1; Periodic by design: 8; Unclear: 11 |
| 3 | Social discomfort | The ask feels costlier than the wait | 10 | 6 | 7 | Strong (descriptive) | Unclear: 10 |
| 4 | Group expectations | Unspoken rules decide who pays and who chases | 10 | 7 | 7 | Strong (descriptive) | Within 7 days: 1; After 7 days: 1; Periodic by design: 4; Unclear: 4 |
| 5 | Trust and accountability | Low trust turns a balance into avoidance | 10 | 8 | 5 | Strong (descriptive) | Unclear: 10 |
| 6 | Forgetfulness | Out of sight, out of balance | 7 | 3 | 7 | Moderate (descriptive) | After 7 days: 1; Unclear: 6 |
| 7 | Incorrect expense records | The ledger is not trusted as a shared truth | 7 | 6 | 6 | Strong (descriptive) | Within 7 days: 1; After 7 days: 1; Periodic by design: 1; Unclear: 4 |
| 8 | Disagreements | Disputed shares stall closure | 2 | 2 | 2 | Moderate (descriptive) | Periodic by design: 1; Unclear: 1 |
| 9 | Cash-flow constraints | Repayment waits for the next inflow | 1 | 0 | 1 | Emerging / thin | Unclear: 1 |

_Timing mix is context only: a theme describes a reported problem, not a measured cause of delay. Most items in every theme are timing-unclear because public feedback rarely states a duration._

#### 5.1 Product friction — The path from recorded expense to settled money breaks
*22 support units · 22 items · 13 sources · Strong (descriptive)*

**Interpretation (AI interpretation):** Experiences describe manual entry, confusing workflows, paywalls, notification fatigue, payout delays or awkward hand-offs between the app and a payment rail.

**Support:** 22 support unit(s) from 22 evidence item(s) across 13 source(s); 17 first-hand support units across 13 independent sources. Content type: Strong (descriptive) is a descriptive rubric, not a statistical confidence level.

**Direct quotes (verbatim):**
- “can't expect everyone at work to install it” — E010 (S001, https://news.ycombinator.com/item?id=9785083)
- “struggled with the ux” — E015 (S002, https://news.ycombinator.com/item?id=20755844)
- “clunky” — E015 (S002, https://news.ycombinator.com/item?id=20755844)
- “slow to” — E015 (S002, https://news.ycombinator.com/item?id=20755844)
- “awkwardness” — E016 (S003, https://news.ycombinator.com/item?id=14425403)
- “hate the awkwardness around splitting a bill or asking” — E016 (S003, https://news.ycombinator.com/item?id=14425403)

**Explicit causal clauses (verbatim; may explain a workaround or outcome, not necessarily a delay):**
- “because Splitwise simplifies debts, which makes it hard to track which Venmo transactions match up with which budget category.” — E051 (S102)

**Workarounds mentioned (verbatim):**
- “Other times, I know that there will be many shared expenses and I just wanted a quick way to track the expenses over time and settle up at the end or when the difference is owed is meaningful.” — E016 (S003)
- “If you use this, continue to use Venmo.” — E033 (S201)
- “Whatsapp is better i think🙂‍↕️” — E037 (S202)
- “One feature I can’t seem to figure out without a confusing workaround — it would be great to be able to record individual real world payments from one group member to another that is a different amount than the total…” — E044 (S204)

**Counter-examples / nuance:**
- Qualifying or positive language: “works great”. — E010 (S001)
- Settlement timing is within 7 days for this item despite the theme. — E032 (S201)
- Qualifying or positive language: “worked great”. — E033 (S201)
- Qualifying or positive language: “Worked great”. — E047 (S205)

**Open questions (unvalidated):**
- Which friction points happen before payment versus after payment is sent?
- Are payout delays being mistaken for debtor delays?
- Which steps could be removed without adding reminders, incentives or payment-rail changes?

**Traceability:** evidence E010, E015, E016, E030, E031, E032, E033, E034, E035, E037, E038, E040 … (+10); sources S001, S002, S003, S101, S102, S103, S105, S201, S202, S203 … (+3). Methods mentioned: Splitwise (7), Venmo (6), Card (3), Email (3), PayPal (1), Splitwise Pay (1).

#### 5.2 Convenience and fewer transfers — Small balances are batched, netted or absorbed
*21 support units · 21 items · 15 sources · Strong (descriptive)*

**Interpretation (AI interpretation):** Experiences describe combining payments, simplifying debts, taking turns or avoiding transfers because the overhead feels larger than the balance. Convenience can speed closure or deliberately push it beyond seven days.

**Support:** 21 support unit(s) from 21 evidence item(s) across 15 source(s); 15 first-hand support units across 15 independent sources. Content type: Strong (descriptive) is a descriptive rubric, not a statistical confidence level.

**Direct quotes (verbatim):**
- “take turns paying” — E008 (S001, https://news.ycombinator.com/item?id=9785083)
- “everyone has a big bill once in a while” — E008 (S001, https://news.ycombinator.com/item?id=9785083)
- “reasonably consistent” — E008 (S001, https://news.ycombinator.com/item?id=9785083)
- “in the long run” — E008 (S001, https://news.ycombinator.com/item?id=9785083)
- “micromanagement of getting each dollar” — E008 (S001, https://news.ycombinator.com/item?id=9785083)
- “credit in their system” — E009 (S001, https://news.ycombinator.com/item?id=9785083)

**Explicit causal clauses (verbatim; may explain a workaround or outcome, not necessarily a delay):**
- “so that there's only one transaction instead of two).” — E012 (S001)
- “because you can use those amounts as "accounts" -- I owe you $20 for internet, but 4 days later you owe me $20 for dinner, so we're square.” — E019 (S005)
- “because we want to keep things casual.” — E022 (S006)
- “so that if you owe X to a friend and a friend owes Y to you (where X>Y), the friend who owes you can just pay the friend whom you owe directly.” — E024 (S007)

**Workarounds mentioned (verbatim):**
- “We just take turns paying - it avoids all the micromanagement of getting each dollar back from everybody.” — E008 (S001)
- “I paid for lunch once so I'd have some credit in their system.” — E009 (S001)
- “My favourite feature is the option to simplify debts, minimizing the number of payments that need to be made between people to settle up (their example: if you owe Anna $10 and Anna owes Bob $10, Splitwise tells you to…” — E012 (S001)
- “I used SettleUp for a while, for writing down food expenses (small amounts, frequent, and different amounts per person) It was such a hasslr that I decided to set up a transaction log (person A paid X for Person B for…” — E014 (S002)

**Counter-examples / nuance:**
- Qualifying or positive language: “No need for a transaction”. — E019 (S005)
- Qualifying or positive language: “works great”. — E024 (S007)
- Settlement timing is within 7 days for this item despite the theme. — E051 (S102)
- Qualifying or positive language: “the monthly settle day is 80% of it”. — E062 (S110)

**Open questions (unvalidated):**
- When does batching help closure versus intentionally delay it?
- Do users understand how simplified balances are calculated?
- At what balance size or group size does batching become the default?

**Traceability:** evidence E008, E009, E012, E014, E019, E020, E022, E024, E025, E030, E036, E051 … (+9); sources S001, S002, S005, S006, S007, S102, S103, S104, S105, S106 … (+5). Methods mentioned: Splitwise (13), Venmo (3), Email (3), Paper / post-it notes (2), Taking turns paying (1), Settle Up (1).

#### 5.3 Social discomfort — The ask feels costlier than the wait
*10 support units · 10 items · 7 sources · Strong (descriptive)*

**Interpretation (AI interpretation):** Experiences describe hesitation, embarrassment or fear of appearing petty when asking for repayment. Delayed or still-open balances appear alongside this discomfort, but the evidence does not establish that discomfort causes every delay.

**Support:** 10 support unit(s) from 10 evidence item(s) across 7 source(s); 6 first-hand support units across 7 independent sources. Content type: Strong (descriptive) is a descriptive rubric, not a statistical confidence level.

**Direct quotes (verbatim):**
- “tracking/shame” — E003 (S001, https://news.ycombinator.com/item?id=9785083)
- “tracking/shame” — E003 (S001, https://news.ycombinator.com/item?id=9785083)
- “hate trying to 'collect dues” — E004 (S001, https://news.ycombinator.com/item?id=9785083)
- “nagging late payers” — E004 (S001, https://news.ycombinator.com/item?id=9785083)
- “hate trying to 'collect” — E004 (S001, https://news.ycombinator.com/item?id=9785083)
- “everyone else repays” — E004 (S001, https://news.ycombinator.com/item?id=9785083)

**Explicit causal clauses (verbatim; may explain a workaround or outcome, not necessarily a delay):**
- “because it's not something they normally do, and no one enjoys playing debt collector.” — E018 (S005)

**Workarounds mentioned (verbatim):**
- “We used to use a tracking/shame trello board (unpayed/paid/verified columns).” — E003 (S001)
- “Instead of you nagging late payers, the app could send email reminders to them.” — E004 (S001)
- “I've used it with friends on vacation (uber rides, hotel/airbnb, dinners, etc), I've used it with roommates (electric bill, rent, etc), and now I use it with my boyfriend (rent, groceries, utilities, furniture, tools,…” — E013 (S002)
- “Other times, I know that there will be many shared expenses and I just wanted a quick way to track the expenses over time and settle up at the end or when the difference is owed is meaningful.” — E016 (S003)

**Counter-examples / nuance:**
- Qualifying or positive language: “nothing was left unpaid”. — E003 (S001)
- Qualifying or positive language: “work great”. — E007 (S001)
- Qualifying or positive language: “rarely have to actually settle up”. — E013 (S002)

**Open questions (unvalidated):**
- How often does discomfort actually delay the ask past seven days?
- Is the barrier the social act of asking, or uncertainty about what is owed?
- Which relationships (friends, roommates, colleagues, couples) create the strongest hesitation?

**Traceability:** evidence E003, E004, E007, E013, E016, E018, E034, E048, E057, E059; sources S001, S002, S003, S005, S101, S108, S201. Methods mentioned: Email (3), Splitwise (3), Cash (2), Trello (1), Taking turns paying (1), Venmo (1).

#### 5.4 Group expectations — Unspoken rules decide who pays and who chases
*10 support units · 10 items · 7 sources · Strong (descriptive)*

**Interpretation (AI interpretation):** Experiences reference assumed routines, turn-taking, fixed settle days or fairness norms. These arrangements can create order, or hide who is responsible for closing a balance.

**Support:** 10 support unit(s) from 10 evidence item(s) across 7 source(s); 7 first-hand support units across 7 independent sources. Content type: Strong (descriptive) is a descriptive rubric, not a statistical confidence level.

**Direct quotes (verbatim):**
- “hate trying to 'collect dues” — E004 (S001, https://news.ycombinator.com/item?id=9785083)
- “nagging late payers” — E004 (S001, https://news.ycombinator.com/item?id=9785083)
- “hate trying to 'collect” — E004 (S001, https://news.ycombinator.com/item?id=9785083)
- “everyone else repays” — E004 (S001, https://news.ycombinator.com/item?id=9785083)
- “take turns paying” — E004 (S001, https://news.ycombinator.com/item?id=9785083)
- “roster of "person paying” — E004 (S001, https://news.ycombinator.com/item?id=9785083)

**Workarounds mentioned (verbatim):**
- “Instead of you nagging late payers, the app could send email reminders to them.” — E004 (S001)
- “I used to live with 3 roommates and we kept a spreadsheet in google docs of who paid for what (bills, shared groceries, etc.) The spreadsheet automatically figured out who owed who and how much.” — E005 (S001)
- “We just take turns paying - it avoids all the micromanagement of getting each dollar back from everybody.” — E008 (S001)
- “If you guys have a common WhatsApp group, just put the message there that guys please clear up the splitwise debts, need the money!” — E050 (S101)

**Counter-examples / nuance:**
- Qualifying or positive language: “worked surprisingly well”. — E005 (S001)
- Settlement timing is within 7 days for this item despite the theme. — E049 (S101)
- Qualifying or positive language: “the monthly settle day is 80% of it”. — E062 (S110)

**Open questions (unvalidated):**
- Which group norms accelerate settlement, and which merely postpone it?
- Who is expected to record, remind and absorb leftovers in each group?
- How are expectations set when a new member joins a group?

**Traceability:** evidence E004, E005, E008, E049, E050, E052, E054, E055, E058, E062; sources S001, S101, S103, S105, S106, S108, S110. Methods mentioned: Splitwise (4), Cash (2), Taking turns paying (2), Email (2), Spreadsheet (1), WhatsApp (1).

#### 5.5 Trust and accountability — Low trust turns a balance into avoidance
*10 support units · 10 items · 5 sources · Strong (descriptive)*

**Interpretation (AI interpretation):** Experiences describe reliability concerns, avoidance, non-payment or public shame. Some reports explicitly caution that non-payment is not always intentional.

**Support:** 10 support unit(s) from 10 evidence item(s) across 5 source(s); 8 first-hand support units across 5 independent sources. Content type: Strong (descriptive) is a descriptive rubric, not a statistical confidence level.

**Direct quotes (verbatim):**
- “didn't actually pay up” — E001 (S001, https://news.ycombinator.com/item?id=9785083)
- “tracking/shame” — E003 (S001, https://news.ycombinator.com/item?id=9785083)
- “tracking/shame” — E003 (S001, https://news.ycombinator.com/item?id=9785083)
- “hate trying to 'collect dues” — E004 (S001, https://news.ycombinator.com/item?id=9785083)
- “nagging late payers” — E004 (S001, https://news.ycombinator.com/item?id=9785083)
- “hate trying to 'collect” — E004 (S001, https://news.ycombinator.com/item?id=9785083)

**Explicit causal clauses (verbatim; may explain a workaround or outcome, not necessarily a delay):**
- “because we want to keep things casual.” — E022 (S006)

**Workarounds mentioned (verbatim):**
- “We used to use a tracking/shame trello board (unpayed/paid/verified columns).” — E003 (S001)
- “Instead of you nagging late payers, the app could send email reminders to them.” — E004 (S001)
- “I used to live with 3 roommates and we kept a spreadsheet in google docs of who paid for what (bills, shared groceries, etc.) The spreadsheet automatically figured out who owed who and how much.” — E005 (S001)
- “Back in 2019 I created a Google Spreadsheet titled "family debts" that allows my family (4 siblings and my parents) to record when we owe each other money, and periodically settle up.” — E017 (S004)

**Counter-examples / nuance:**
- Qualifying or positive language: “nothing was left unpaid”. — E003 (S001)
- Qualifying or positive language: “worked surprisingly well”. — E005 (S001)
- Qualifying or positive language: “work great”. — E007 (S001)

**Open questions (unvalidated):**
- How do users distinguish a forgotten debt from an unwilling debtor?
- What history or context would help without creating shame or surveillance?
- How common is permanent non-payment compared with slow payment?

**Traceability:** evidence E001, E003, E004, E005, E007, E017, E021, E022, E041, E048; sources S001, S004, S006, S101, S204. Methods mentioned: Cash (4), Email (4), Splitwise (3), Spreadsheet (2), PayPal (1), Google Pay / GPay (1).

#### 5.6 Forgetfulness — Out of sight, out of balance
*7 support units · 8 items · 7 sources · Moderate (descriptive)*

**Interpretation (AI interpretation):** Experiences describe debts or settlement actions slipping out of view. The evidence often points to memory and visibility, not refusal to pay.

**Support:** 7 support unit(s) from 8 evidence item(s) across 7 source(s); 3 first-hand support units across 7 source(s). Content type: Moderate (descriptive) is a descriptive rubric, not a statistical confidence level.

**Direct quotes (verbatim):**
- “forgetting” — E002 (S001, https://news.ycombinator.com/item?id=9785083)
- “memory is obstructed” — E006 (S001, https://news.ycombinator.com/item?id=9785083)
- “debt collector” — E018 (S005, https://news.ycombinator.com/item?id=5339688)
- “forget” — E018 (S005, https://news.ycombinator.com/item?id=5339688)
- “awkward” — E034 (S201, https://apps.apple.com/us/app/splitwise/id458023433)
- “accidentally missed” — E034 (S201, https://apps.apple.com/us/app/splitwise/id458023433)

**Explicit causal clauses (verbatim; may explain a workaround or outcome, not necessarily a delay):**
- “because it's not something they normally do, and no one enjoys playing debt collector.” — E018 (S005)
- “so that if Rebecca owes Kara money and Kara owes Eve money, it just keeps track of the balances so that in the end Rebecca owes Eve.” — E063 (S301)
- “because users always make cash payments and then forget to ‘Settle up’ in the app.” — E065 (S401)

**Workarounds mentioned (verbatim):**
- “I take a picture of the restaurant bill, in case my memory is obstructed by alcohol.” — E006 (S001)
- “I had to remind my roommates three times to input their expenses so that we could settle up.” — E052 (S103)

**Open questions (unvalidated):**
- How long do balances remain forgotten before someone acts?
- Is forgetting triggered by the payer not recording, the debtor not checking, or the tool not surfacing the balance?
- What passive visibility (without automated nudges) would help people remember on their own?

**Traceability:** evidence E002, E006, E018, E027, E034, E052, E063, E065; sources S001, S005, S009, S103, S201, S301, S401. Methods mentioned: Cash (3), Venmo (2), Email (1), Google Sheets (1), Spreadsheet (1), Paper / post-it notes (1).

#### 5.7 Incorrect expense records — The ledger is not trusted as a shared truth
*7 support units · 7 items · 6 sources · Strong (descriptive)*

**Interpretation (AI interpretation):** Experiences describe wrong calculations, missing or late entries, thin detail or records that cannot answer 'what for?'. Record quality affects whether people can verify and act on a balance.

**Support:** 7 support unit(s) from 7 evidence item(s) across 6 source(s); 6 first-hand support units across 6 independent sources. Content type: Strong (descriptive) is a descriptive rubric, not a statistical confidence level.

**Direct quotes (verbatim):**
- “who paid for what” — E005 (S001, https://news.ycombinator.com/item?id=9785083)
- “everyone agreed in principle” — E005 (S001, https://news.ycombinator.com/item?id=9785083)
- “not entering your updates was effectively” — E005 (S001, https://news.ycombinator.com/item?id=9785083)
- “doesn't show any detail” — E042 (S204, https://apps.apple.com/us/app/tricount-split-settle-bills/id349866256)
- “impossible to ask” — E042 (S204, https://apps.apple.com/us/app/tricount-split-settle-bills/id349866256)
- “manual check” — E043 (S204, https://apps.apple.com/us/app/tricount-split-settle-bills/id349866256)

**Explicit causal clauses (verbatim; may explain a workaround or outcome, not necessarily a delay):**
- “because Splitwise simplifies debts, which makes it hard to track which Venmo transactions match up with which budget category.” — E051 (S102)

**Workarounds mentioned (verbatim):**
- “I used to live with 3 roommates and we kept a spreadsheet in google docs of who paid for what (bills, shared groceries, etc.) The spreadsheet automatically figured out who owed who and how much.” — E005 (S001)
- “I ended up having to take all the expenses out of the app and put them in a spreadsheet to figure out who really owed whom.” — E046 (S205)
- “I had to remind my roommates three times to input their expenses so that we could settle up.” — E052 (S103)
- “two things actually helped: a fixed settle day, like the monthly totalling someone mentioned above, and a photo of the receipt so there's no second argument about whether it was 40 or 60.” — E062 (S110)

**Counter-examples / nuance:**
- Qualifying or positive language: “worked surprisingly well”. — E005 (S001)
- Settlement timing is within 7 days for this item despite the theme. — E051 (S102)
- Qualifying or positive language: “the monthly settle day is 80% of it”. — E062 (S110)

**Open questions (unvalidated):**
- How often do record errors delay settlement past seven days?
- Do users want more itemisation, a calculation trail, or both?
- When records and real payments diverge, where does closure break down?

**Traceability:** evidence E005, E042, E043, E046, E051, E052, E062; sources S001, S102, S103, S110, S204, S205. Methods mentioned: Spreadsheet (2), Splitwise (2), Venmo (2), Cash (1), YNAB (1).

#### 5.8 Disagreements — Disputed shares stall closure
*2 support units · 2 items · 2 sources · Moderate (descriptive)*

**Interpretation (AI interpretation):** Experiences describe arguments or disputes about amounts, participation or fairness. Disagreement can block settlement even when money is available.

**Support:** 2 support unit(s) from 2 evidence item(s) across 2 source(s); 2 first-hand support units across 2 source(s). Content type: Moderate (descriptive) is a descriptive rubric, not a statistical confidence level.

**Direct quotes (verbatim):**
- “disputed” — E041 (S204, https://apps.apple.com/us/app/tricount-split-settle-bills/id349866256)
- “reliable” — E041 (S204, https://apps.apple.com/us/app/tricount-split-settle-bills/id349866256)
- “blind trust” — E041 (S204, https://apps.apple.com/us/app/tricount-split-settle-bills/id349866256)
- “argument” — E062 (S110, https://www.reddit.com/r/roommates/comments/1uaoqdp/how_do_you_keep_track_of_shared_expenses_with/)
- “second argument” — E062 (S110, https://www.reddit.com/r/roommates/comments/1uaoqdp/how_do_you_keep_track_of_shared_expenses_with/)
- “no second argument” — E062 (S110, https://www.reddit.com/r/roommates/comments/1uaoqdp/how_do_you_keep_track_of_shared_expenses_with/)

**Workarounds mentioned (verbatim):**
- “two things actually helped: a fixed settle day, like the monthly totalling someone mentioned above, and a photo of the receipt so there's no second argument about whether it was 40 or 60.” — E062 (S110)

**Counter-examples / nuance:**
- Qualifying or positive language: “the monthly settle day is 80% of it”. — E062 (S110)

**Open questions (unvalidated):**
- How often is a dispute about the amount versus who should pay or when?
- What evidence would parties accept as a shared source of truth?
- How many delayed balances are disputed rather than merely forgotten?

**Traceability:** evidence E041, E062; sources S110, S204. Methods mentioned: Tricount (1).

#### 5.9 Cash-flow constraints — Repayment waits for the next inflow
*1 support units · 1 items · 1 sources · Emerging / thin*

**Interpretation (AI interpretation):** Experiences link repayment timing to salary, payday, tight budgets or competing obligations. This is a timing mismatch, not evidence of unwillingness to pay.

**Support:** 1 support unit(s) from 1 evidence item(s) across 1 source(s); Only 0 first-hand support unit(s) across 1 source(s); treat as a lead, not a conclusion. Content type: Emerging / thin is a descriptive rubric, not a statistical confidence level.

**Direct quotes (verbatim):**
- “no money” — E011 (S001, https://news.ycombinator.com/item?id=9785083)

**Workarounds mentioned (verbatim):**
- “Cash in hand before ordering.” — E011 (S001)

**Counter-examples / nuance:**
- Qualifying or positive language: “no problem”. — E011 (S001)

**Open questions (unvalidated):**
- How much of post-seven-day settlement is explained by pay cycles rather than intent?
- Do people communicate cash-flow constraints in advance, or discover them only when chasing?
- Which segments experience the sharpest mismatch between expense timing and payday?

**Traceability:** evidence E011; sources S001. Methods mentioned: Cash (1).

**Contradictions, counter-evidence and nuance**

| Point | Detail | Evidence IDs |
| --- | --- | --- |
| Periodic settlement is often intentional, not a failure | Some experiences describe a deliberate recurring rhythm (for example a fixed monthly settle day). That can be a legitimate routine while still leaving expenses open beyond seven days, so it should not be framed as unwillingness or irresponsibility. | E019, E025, E053, E054, E055, E056 |
| Most public feedback does not state settlement timing | 52 of 66 evidence items are classified as timing-unclear. They are still useful for understanding problems, but they cannot be counted as fast, late or periodic settlements. | — |
| No direct 0–1 day settlement examples in the seed corpus | Fast settlement (same day or next day) is not directly evidenced in the current corpus. Whether it is rare or simply rarely written about is unknown. | — |
| The same habit can speed closure or postpone it | Netting, batching and taking turns reduce transfer effort, and some people describe them as helpful. They can also be deliberate reasons to settle only monthly or 'when the balance gets big', pushing individual expenses beyond seven days. | E008, E009, E012, E014, E019, E020 |
| Product documentation and secondary research are kept separate | Documentation and a secondary UX case study are included for context only. They are never counted as first-hand user experiences, and product statements about reminders or cadence are not treated as user settlement timing. | E022, E063, E064, E065, E066 |

_These points guard against over-reading the themes and timing counts._

*[Method / definition]*

- Every count describes the loaded corpus (a self-selected public convenience sample), not a market or population.
- Patterns are associations. Theme support does not prove that a theme caused a delay or that fixing it would accelerate settlement.
- Coded themes, roles and segments come from a deterministic cue-based analyzer (or validated LLM refinement); miscoding is possible. Use Mode 5 to inspect and correct.
- Timing categories describe what the text states. Most public feedback does not state a settlement duration and is left as unclear.
- Reasons are never assumed: a late or missing payment is not treated as unwillingness to pay.

## 6. Settlement Timing Findings

**[Method / definition]** Settlement timing is the primary outcome for the business objective. Each item is placed in exactly one category only when the text supports it; otherwise it stays unclear. Periodic settlement is a separate, intentional rhythm rather than a late payment, and payout or withdrawal delays describe the product or rail rather than a debtor's behaviour.

**Settlement timing distribution**

| Category | Evidence items | Share of evidence | Support units | Share of support units |
| --- | --- | --- | --- | --- |
| Fast settlement | 0 | 0.0% | 0 | 0.0% |
| Settlement within seven days | 3 | 4.5% | 3 | 4.6% |
| Settlement after seven days | 2 | 3.0% | 2 | 3.1% |
| Intentional periodic settlement | 9 | 13.6% | 9 | 13.8% |
| Unclear settlement timing | 52 | 78.8% | 51 | 78.5% |

_Counts describe this convenience sample only and cannot be used as market settlement rates. Totals: 66 evidence items, 65 support units._

> **How to read these numbers**
> Timing is stated for 21.2% of evidence items (21.5% of support units). Unclear items are not failures to classify: they are items where public feedback talks about problems, tools or norms without saying how long settlement took. Shares describe this convenience sample only and must never be reported as market settlement rates.

- **[AI interpretation]** Settlement within seven days: 3 evidence item(s), 3 support unit(s) across 3 source(s) (2 first-hand support units across 3 source(s)). Repayment observed within 2–7 days. Counts toward the seven-day objective. _(evidence: E032, E049, E051 | sources: S101 (https://www.reddit.com/r/AskIndia/comments/1g8msmf/few_friends_havent_paid_and_cleared_their/); S102 (https://www.reddit.com/r/ynab/comments/oga0dp/venmosplitwise_transactions_driving_me_crazy/); S201 (https://apps.apple.com/us/app/splitwise/id458023433))_
- **[AI interpretation]** Settlement after seven days: 2 evidence item(s), 2 support unit(s) across 2 source(s) (2 first-hand support units across 2 source(s)). Repayment reported at eight days or later. Reasons are not assumed: the text may point to records, forgetfulness, cash flow, product friction or intentional batching. _(evidence: E033, E052 | sources: S103 (https://www.reddit.com/r/roommates/comments/1lni3v1/splitwise_is_driving_me_insane_-_anyone_else/); S201 (https://apps.apple.com/us/app/splitwise/id458023433))_
- **[AI interpretation]** Intentional periodic settlement: 9 evidence item(s), 9 support unit(s) across 9 source(s) (6 first-hand support units across 9 independent sources). A recurring settlement rhythm (for example monthly) is described as intentional. Periodic settlement is not necessarily a failure of intent, but by design it leaves many expenses open beyond seven days. _(evidence: E019, E025, E053, E054, E055, E056, E058, E060 | sources: S005 (https://news.ycombinator.com/item?id=5339688); S007 (https://news.ycombinator.com/item?id=14833269); S104 (https://www.reddit.com/r/Frugal/comments/q65xv8/for_those_of_you_with_roommates_how_do_you_manage/); S105 (https://www.reddit.com/r/budget/comments/1pb9246/how_do_you_track_shared_bills_as_a_couple_so_no/); S106 (https://www.reddit.com/r/CanadaPersonalFinance/comments/1ugbwmu/not_married_couple_finance_splitting/); S107 (https://www.reddit.com/r/copilotmoney/comments/1i262h8/budgeting_with_splitwise/); S108 (https://www.reddit.com/r/Chennai/comments/w2nlqy/how_to_ask_your_friends_to_pay_back/); S109 (https://www.reddit.com/r/UKPersonalFinance/comments/1w45ikl/what_is_the_best_way_to_open_a_shared_bank/))_
- **[Direct evidence]** 52 evidence item(s) remain timing-unclear. Main reasons: no settlement timing stated (44); open / unsettled balance, but no duration stated (3); product documentation (not a user's settlement timing) (3); vague delay ('took a long time'), but no duration stated (2). These items still inform theme and landscape analysis. _(evidence: E001, E002, E003, E004, E005, E006 | sources: S001 (https://news.ycombinator.com/item?id=9785083))_

**Timing-labelled examples (verbatim excerpts; full list in Appendix B)**

| Timing | Evidence | Source | Timing phrase | Basis | Excerpt |
| --- | --- | --- | --- | --- | --- |
| Within 7 days | E032 | S201 | it's been almost 5 days | duration_2_7_days | It’s been almost 5 days still money not deposited |
| Within 7 days | E049 | S101 | within a week | duration_2_7_days | Next time, make sure you settle up within a week. Anything more, and they forget all the fun they had and only remember you asking them money. |
| Within 7 days | E051 | S102 | up to a week | duration_2_7_days | But these transactions have been absolutely driving me crazy because Splitwise simplifies debts, which makes it hard to track which Venmo transactions match up with… |
| After 7 days | E033 | S201 | over a week | open_ended_over_7_days | Splitwise worked great for many years. There’s a new feature called Splitwise pay where people paid directly in the app. Don’t sign up for this! It basically takes over… |
| After 7 days | E052 | S103 | took two weeks | duration_over_7_days | We use Splitwise, and it helps... kind of.  Every time someone pays for something, they’re supposed to add it to the app. Except half the time they forget, or don’t do… |
| Periodic by design | E019 | S005 | settle up, if need be, at the end of the month | periodic_phrase:month-end rhythm | Back in the dark ages my roommates and I just kept a running tally of who owes what on the whiteboard. Kinda nice because you can use those amounts as "accounts" -- I… |
| Periodic by design | E025 | S007 | once a month | periodic_phrase:recurring cadence | Youve been able to press the $ since 2015 to send money in group chats. What it doesnt do that would be even better is include a clone of splitwise. To keep track of… |
| Periodic by design | E053 | S104 | close it out" after a month | periodic_phrase:recurring batch | Agree with split wise. I’ve used it for trips woth people and the nice feature is it does all the math for you so instead of transferring money any time you buy… |
| Periodic by design | E054 | S105 | every month | periodic_phrase:recurring cadence | I love splitwise for this, it has everything you need. But it’s not automatic, if it’s not a scheduled transaction then you have to input it. Also, if you can make it… |
| Periodic by design | E055 | S106 | at the end of the month whoever owes more sends an e transfer | periodic_phrase:month-end rhythm | I make slightly more than my partner so we split 53/47. We just have an excel sheet and put in all the shared expenses and who paid it and at the end of the month… |
| Unclear | E001 | S001 | — | unsettled_without_duration | Example scenario: Recently a bunch of us at the office were all craving pizza for lunch, and so we decided to put in an order for about 12 or so people, coming to ~$130… |
| Unclear | E002 | S001 | — | no_timing_signal | No it wasn't like that, it was just a chill thing we all did one day, and I don't think anyone was trying to short anyone else. I can excuse forgetting here and there,… |
| Unclear | E003 | S001 | — | vague_delay_without_duration | We used to use a tracking/shame trello board (unpayed/paid/verified columns). The debts sometimes took a long time to be paid, but nothing was left unpaid. |
| Unclear | E004 | S001 | — | vague_delay_without_duration | That's strange because when we do this, the person who initially paid usually ends up with more cash back after everyone else repays. Maybe this is a good way to… |
| Unclear | E005 | S001 | — | no_timing_signal | I used to live with 3 roommates and we kept a spreadsheet in google docs of who paid for what (bills, shared groceries, etc.) The spreadsheet automatically figured out… |

_Timing phrases are exact spans from the excerpt. 'over a week', 'a few months later' and similar spans bound the duration without proving who was late or why._

**Why items are timing-unclear**

| Basis | Items |
| --- | --- |
| No settlement timing stated | 44 |
| Open / unsettled balance, but no duration stated | 3 |
| Product documentation (not a user's settlement timing) | 3 |
| Vague delay ('took a long time'), but no duration stated | 2 |

_No timing signal includes items that mention settlement without any duration. Open-ended and threshold-spanning durations are kept unclear rather than forced into a category._

**Themes co-occurring with after-seven-day or periodic timing (descriptive, not causal)**

| Timing category | Theme | Items with both | Items in category | Evidence IDs |
| --- | --- | --- | --- | --- |
| After 7 days | Product friction | 2 | 2 | E033, E052 |
| After 7 days | Forgetfulness | 1 | 2 | E052 |
| After 7 days | Incorrect expense records | 1 | 2 | E052 |
| After 7 days | Group expectations | 1 | 2 | E052 |
| After 7 days | Convenience and fewer transfers | 1 | 2 | E052 |
| Periodic by design | Convenience and fewer transfers | 8 | 9 | E019, E025, E053, E054, E055, E056, E060, E062 |
| Periodic by design | Group expectations | 4 | 9 | E054, E055, E058, E062 |
| Periodic by design | Product friction | 1 | 9 | E054 |
| Periodic by design | Disagreements | 1 | 9 | E062 |
| Periodic by design | Incorrect expense records | 1 | 9 | E062 |

_Co-occurrence only. An item can carry several themes; the corpus cannot establish that a theme caused the timing, and many timing-unclear items carry the same themes._

**[Method / definition]** No cause is assigned to any timing category. Where a causal clause is quoted in Section 5, it is the author's own wording and may explain a product design choice, a workaround or an unrelated outcome. In particular, delayed repayment is never treated as unwillingness or irresponsibility.

## 7. Opportunity Hypotheses & Prioritisation

> **Read this section as a hypothesis register, not a roadmap**
> Opportunities are hypothesis statements derived from theme patterns. They are not feature recommendations, market forecasts or proof that a mechanism will change settlement timing. Impact and relevance scores are explicitly labelled analyst hypotheses; only the support count and evidence-quality score are computed from the corpus.

**Opportunity hypotheses ranked by weighted index**

| Rank | ID | Theme | Hypothesis title | Index (20–100) | Confidence | Support | Impact | Relevance | Evidence quality | Influenceability | Support units | First-hand units | Sources |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | OPP-product_friction | Product friction | Make the hand-off from recorded expense to settled money legible | 97.0 | 5/5 | 5 | 4 | 5 | 5 | 5 | 22 | 17 | 13 |
| 2 | OPP-convenience_and_fewer_transfers | Convenience and fewer transfers | Make batching a deliberate choice rather than a hidden delay | 85.0 | 5/5 | 5 | 3 | 4 | 5 | 4 | 21 | 15 | 15 |
| 3 | OPP-incorrect_expense_records | Incorrect expense records | Make the shared record verifiable without detective work | 84.0 | 4/5 | 4 | 4 | 4 | 4 | 5 | 7 | 6 | 6 |
| 4 | OPP-social_discomfort | Social discomfort | Reduce the ambiguity that makes asking feel risky | 76.0 | 4/5 | 4 | 4 | 4 | 4 | 3 | 10 | 6 | 7 |
| 5 | OPP-trust_and_accountability | Trust and accountability | Make settlement state transparent without shame or surveillance | 75.0 | 5/5 | 4 | 4 | 3 | 5 | 3 | 10 | 8 | 5 |
| 6 | OPP-forgetfulness | Forgetfulness | Keep open balances visible at the moment people choose to act (without automated nudges) | 65.0 | 3/5 | 4 | 3 | 4 | 3 | 2 | 7 | 3 | 7 |
| 7 | OPP-disagreements | Disagreements | Give both sides the same evidence when a share is questioned | 64.0 | 2/5 | 2 | 4 | 4 | 2 | 4 | 2 | 2 | 2 |
| 8 | OPP-group_expectations | Group expectations | Make existing group arrangements legible, not prescribed | 61.0 | 4/5 | 4 | 2 | 3 | 4 | 2 | 10 | 7 | 7 |
| 9 | OPP-cash_flow_constraints | Cash-flow constraints | Make timing mismatches visible without changing rails or extending credit | 41.0 | 1/5 | 1 | 3 | 4 | 1 | 1 | 1 | 0 | 1 |

_Index = 20 × Σ(weight × score), scores 1–5. Support and evidence quality come from the corpus; impact, relevance and influenceability are analyst judgements under the fixed constraints and are labelled as unvalidated hypotheses._

#### 7.1 Make the hand-off from recorded expense to settled money legible
*OPP-product_friction · Product friction · index 97.0 · confidence 5/5 · 22 support units*

**Hypothesis (unvalidated):** If users can see where a settlement stands across the app-to-payment hand-off (including whether an in-app transfer is still pending), then fewer balances will sit in limbo and more shared expenses will be fully settled within seven days.

**Mechanism (unvalidated):** Removes ambiguity about whether money has actually moved and reduces rework caused by clunky flows.

**Priority:** index 97.0 of 100, confidence 5/5, support 22 support unit(s) / 22 item(s) from 13 source(s).

**Score rationale:** Distinct supporting experiences = 5/5 (computed from corpus support units); User impact = 4/5 (analyst hypothesis (not a finding)); Relevance to seven-day full settlement = 5/5 (analyst hypothesis (not a finding)); Evidence quality = 5/5 (computed from first-hand units and source diversity); Product influenceability (within constraints) = 5/5 (analyst rubric under fixed project constraints).

**Constraint check:** Within constraints: workflow clarity and status transparency are in scope. Do not change UPI/bank payment mechanisms; any payout-speed issue may sit with a payment partner rather than the product.

**What would need to be true (unvalidated assumptions):**
- Users cannot reliably tell 'not paid' apart from 'paid but not yet received'.
- Clear settlement status reduces manual chasing and duplicate payments.
- Some payout delays are controlled by a payment partner, so status clarity and payout speed must be separated.

**Suggested experiment:** Prototype a settlement-status view that separates 'payer sent' from 'recipient received'. Test whether participants can correctly state what is settled and what is pending, then measure time-to-closure in a small pilot without changing payment rails.

**Supporting evidence:** E010, E015, E016, E030, E031, E032, E033, E034, E035, E037, E038, E040 … (+10) · sources: S001, S002, S003, S101, S102, S103, S105, S201, S202, S203 … (+3)

**Counter-examples / nuance:**
- Qualifying or positive language: “works great”. — E010 (S001)
- Settlement timing is within 7 days for this item despite the theme. — E032 (S201)
- Qualifying or positive language: “worked great”. — E033 (S201)

**Research questions:**
- Which friction points happen before payment versus after payment is sent?
- Are payout delays being mistaken for debtor delays?
- Which steps could be removed without adding reminders, incentives or payment-rail changes?

#### 7.2 Make batching a deliberate choice rather than a hidden delay
*OPP-convenience_and_fewer_transfers · Convenience and fewer transfers · index 85.0 · confidence 5/5 · 21 support units*

**Hypothesis (unvalidated):** If users can see each unsettled expense alongside the net position and choose when to settle up, then incidental delay from netting and batching will shrink without removing the convenience people value.

**Mechanism (unvalidated):** Separates 'I prefer one transfer' from 'I did not notice this expense is still open'.

**Priority:** index 85.0 of 100, confidence 5/5, support 21 support unit(s) / 21 item(s) from 15 source(s).

**Score rationale:** Distinct supporting experiences = 5/5 (computed from corpus support units); User impact = 3/5 (analyst hypothesis (not a finding)); Relevance to seven-day full settlement = 4/5 (analyst hypothesis (not a finding)); Evidence quality = 5/5 (computed from first-hand units and source diversity); Product influenceability (within constraints) = 4/5 (analyst rubric under fixed project constraints).

**Constraint check:** Within constraints: clarify net positions and settlement choices. Do not alter payment rails or add incentives.

**What would need to be true (unvalidated assumptions):**
- At least some users would settle an individual expense earlier if they saw it was still open.
- Users want to keep netting and one-transfer settlement; removing convenience would backfire.
- Visibility alone, without reminders or incentives, changes when people choose to settle.

**Suggested experiment:** Prototype an 'open items vs net position' summary. Test whether participants can identify expenses that would otherwise wait for month-end and whether any choose earlier settlement without prompts or rewards.

**Supporting evidence:** E008, E009, E012, E014, E019, E020, E022, E024, E025, E030, E036, E051 … (+9) · sources: S001, S002, S005, S006, S007, S102, S103, S104, S105, S106 … (+5)

**Counter-examples / nuance:**
- Qualifying or positive language: “No need for a transaction”. — E019 (S005)
- Qualifying or positive language: “works great”. — E024 (S007)
- Settlement timing is within 7 days for this item despite the theme. — E051 (S102)

**Research questions:**
- When does batching help closure versus intentionally delay it?
- Do users understand how simplified balances are calculated?
- At what balance size or group size does batching become the default?

#### 7.3 Make the shared record verifiable without detective work
*OPP-incorrect_expense_records · Incorrect expense records · index 84.0 · confidence 4/5 · 7 support units*

**Hypothesis (unvalidated):** If every balance can be traced to clear expense records and a visible calculation trail, then fewer balances will stall on 'what is this for?' or 'is this right?', and more expenses will be fully settled within seven days.

**Mechanism (unvalidated):** Verifiable records reduce clarification loops and disputed shares before a payment is made.

**Priority:** index 84.0 of 100, confidence 4/5, support 7 support unit(s) / 7 item(s) from 6 source(s).

**Score rationale:** Distinct supporting experiences = 4/5 (computed from corpus support units); User impact = 4/5 (analyst hypothesis (not a finding)); Relevance to seven-day full settlement = 4/5 (analyst hypothesis (not a finding)); Evidence quality = 4/5 (computed from first-hand units and source diversity); Product influenceability (within constraints) = 5/5 (analyst rubric under fixed project constraints).

**Constraint check:** Within constraints: records, receipts and calculation transparency are product-controlled. No payment-rail changes required.

**What would need to be true (unvalidated assumptions):**
- Unverifiable balances cause some payers to wait or ask questions before paying.
- An itemised trail or calculation proof answers 'what for?' without adding new friction.
- Record errors are noticed often enough to matter for seven-day settlement.

**Suggested experiment:** Prototype an itemised balance with a calculation trail and partial-payment visibility. Measure time-to-verify, the number of clarification questions in a simulated group task, and confidence that the amount is correct.

**Supporting evidence:** E005, E042, E043, E046, E051, E052, E062 · sources: S001, S102, S103, S110, S204, S205

**Counter-examples / nuance:**
- Qualifying or positive language: “worked surprisingly well”. — E005 (S001)
- Settlement timing is within 7 days for this item despite the theme. — E051 (S102)
- Qualifying or positive language: “the monthly settle day is 80% of it”. — E062 (S110)

**Research questions:**
- How often do record errors delay settlement past seven days?
- Do users want more itemisation, a calculation trail, or both?
- When records and real payments diverge, where does closure break down?

#### 7.4 Reduce the ambiguity that makes asking feel risky
*OPP-social_discomfort · Social discomfort · index 76.0 · confidence 4/5 · 10 support units*

**Hypothesis (unvalidated):** If a shared balance shows clearly what is owed, since when, and what it covers, then both payers and people who owe will find the repayment conversation less ambiguous and settle sooner without anyone having to chase.

**Mechanism (unvalidated):** Turns a personal request into a shared, factual record and lowers the social cost of raising a balance.

**Priority:** index 76.0 of 100, confidence 4/5, support 10 support unit(s) / 10 item(s) from 7 source(s).

**Score rationale:** Distinct supporting experiences = 4/5 (computed from corpus support units); User impact = 4/5 (analyst hypothesis (not a finding)); Relevance to seven-day full settlement = 4/5 (analyst hypothesis (not a finding)); Evidence quality = 4/5 (computed from first-hand units and source diversity); Product influenceability (within constraints) = 3/5 (analyst rubric under fixed project constraints).

**Constraint check:** Within constraints: reduce ambiguity around what is owed. No automated debtor reminders, shaming or social pressure features.

**What would need to be true (unvalidated assumptions):**
- Uncertainty about what is owed or what it covers is part of what makes asking feel awkward.
- A neutral shared record changes willingness to initiate a settlement conversation.
- Reducing awkwardness does not depend on automated reminders or social pressure.

**Suggested experiment:** Prototype a neutral shared-balance view with clear context (what, when, how much). Test willingness to initiate settlement and comprehension in scenarios; do not add reminders, public lists or rankings.

**Supporting evidence:** E003, E004, E007, E013, E016, E018, E034, E048, E057, E059 · sources: S001, S002, S003, S005, S101, S108, S201

**Counter-examples / nuance:**
- Qualifying or positive language: “nothing was left unpaid”. — E003 (S001)
- Qualifying or positive language: “work great”. — E007 (S001)
- Qualifying or positive language: “rarely have to actually settle up”. — E013 (S002)

**Research questions:**
- How often does discomfort actually delay the ask past seven days?
- Is the barrier the social act of asking, or uncertainty about what is owed?
- Which relationships (friends, roommates, colleagues, couples) create the strongest hesitation?

#### 7.5 Make settlement state transparent without shame or surveillance
*OPP-trust_and_accountability · Trust and accountability · index 75.0 · confidence 5/5 · 10 support units*

**Hypothesis (unvalidated):** If each person can see a neutral, shared history of what has been settled and what remains, then uncertainty about whether someone will pay will block fewer balances — without public shaming, scores or enforcement.

**Mechanism (unvalidated):** Replaces guesswork about reliability with current, shared facts.

**Priority:** index 75.0 of 100, confidence 5/5, support 10 support unit(s) / 10 item(s) from 5 source(s).

**Score rationale:** Distinct supporting experiences = 4/5 (computed from corpus support units); User impact = 4/5 (analyst hypothesis (not a finding)); Relevance to seven-day full settlement = 3/5 (analyst hypothesis (not a finding)); Evidence quality = 5/5 (computed from first-hand units and source diversity); Product influenceability (within constraints) = 3/5 (analyst rubric under fixed project constraints).

**Constraint check:** Within constraints: neutral, private settlement state and history only. No public shaming, reliability scores, gamification or enforcement.

**What would need to be true (unvalidated assumptions):**
- Uncertainty about another person's reliability causes some people to avoid or absorb a balance.
- Neutral visibility helps without creating shame or surveillance dynamics.
- A meaningful share of unpaid balances is disputed, forgotten or slow rather than permanently refused.

**Suggested experiment:** Test a private 'settlement history' view that shows only facts (settled / open, dates, items). Measure comprehension and comfort, and check explicitly for shaming effects or reduced willingness to share expenses.

**Supporting evidence:** E001, E003, E004, E005, E007, E017, E021, E022, E041, E048 · sources: S001, S004, S006, S101, S204

**Counter-examples / nuance:**
- Qualifying or positive language: “nothing was left unpaid”. — E003 (S001)
- Qualifying or positive language: “worked surprisingly well”. — E005 (S001)
- Qualifying or positive language: “work great”. — E007 (S001)

**Research questions:**
- How do users distinguish a forgotten debt from an unwilling debtor?
- What history or context would help without creating shame or surveillance?
- How common is permanent non-payment compared with slow payment?

#### 7.6 Keep open balances visible at the moment people choose to act (without automated nudges)
*OPP-forgetfulness · Forgetfulness · index 65.0 · confidence 3/5 · 7 support units*

**Hypothesis (unvalidated):** If unsettled balances are easy to see when a user opens the app or records a new expense, then debts that lapse out of sight will be missed less often — using only passive visibility, because automated reminders and nudges to debtors are out of scope.

**Mechanism (unvalidated):** Supports self-initiated recall rather than prompting the person who owes.

**Priority:** index 65.0 of 100, confidence 3/5, support 7 support unit(s) / 8 item(s) from 7 source(s).

**Score rationale:** Distinct supporting experiences = 4/5 (computed from corpus support units); User impact = 3/5 (analyst hypothesis (not a finding)); Relevance to seven-day full settlement = 4/5 (analyst hypothesis (not a finding)); Evidence quality = 3/5 (computed from first-hand units and source diversity); Product influenceability (within constraints) = 2/5 (analyst rubric under fixed project constraints).

**Constraint check:** Tight constraint: automated debtor reminders and nudges are prohibited. Only passive visibility, user-initiated checks or payer-side aids are admissible, so influenceability is low.

**What would need to be true (unvalidated assumptions):**
- Some open balances persist because neither side sees them, not because of refusal or cash constraints.
- A user who notices a balance on their own is more likely to settle than one who is prompted by an automated message.
- Passive visibility does not amount to a disguised nudge or create notification fatigue.

**Suggested experiment:** Test a passive 'open balances' surface shown only on user-initiated visits. Measure whether users notice and act on balances without any automated reminders, and avoid notification-style prompts entirely.

**Supporting evidence:** E002, E006, E018, E027, E034, E052, E063, E065 · sources: S001, S005, S009, S103, S201, S301, S401

**Research questions:**
- How long do balances remain forgotten before someone acts?
- Is forgetting triggered by the payer not recording, the debtor not checking, or the tool not surfacing the balance?
- What passive visibility (without automated nudges) would help people remember on their own?

#### 7.7 Give both sides the same evidence when a share is questioned
*OPP-disagreements · Disagreements · index 64.0 · confidence 2/5 · 2 support units*

**Hypothesis (unvalidated):** If participants can see the items, people and calculation behind a balance, then disputes over shares can be resolved with less back-and-forth and settle sooner.

**Mechanism (unvalidated):** A shared evidentiary record narrows disagreement to preferences rather than facts.

**Priority:** index 64.0 of 100, confidence 2/5, support 2 support unit(s) / 2 item(s) from 2 source(s).

**Score rationale:** Distinct supporting experiences = 2/5 (computed from corpus support units); User impact = 4/5 (analyst hypothesis (not a finding)); Relevance to seven-day full settlement = 4/5 (analyst hypothesis (not a finding)); Evidence quality = 2/5 (computed from first-hand units and source diversity); Product influenceability (within constraints) = 4/5 (analyst rubric under fixed project constraints).

**Constraint check:** Within constraints: shared records and calculation transparency can reduce avoidable disputes; a product cannot force agreement.

**What would need to be true (unvalidated assumptions):**
- Many disputes are about facts (who paid, how much, who was included) rather than willingness to pay.
- A shared record is accepted by both sides as the source of truth.
- Fewer factual disputes shorten time-to-settlement.

**Suggested experiment:** Run paired scenario tests where two users must resolve a contested balance using either a plain total or an itemised record; measure time to agreement and remaining disputes.

**Supporting evidence:** E041, E062 · sources: S110, S204

**Counter-examples / nuance:**
- Qualifying or positive language: “the monthly settle day is 80% of it”. — E062 (S110)

**Research questions:**
- How often is a dispute about the amount versus who should pay or when?
- What evidence would parties accept as a shared source of truth?
- How many delayed balances are disputed rather than merely forgotten?

#### 7.8 Make existing group arrangements legible, not prescribed
*OPP-group_expectations · Group expectations · index 61.0 · confidence 4/5 · 10 support units*

**Hypothesis (unvalidated):** If a group's chosen settlement rhythm and who is responsible for recording are visible to members, then unclear or new members will leave fewer balances open — without the product prescribing norms.

**Mechanism (unvalidated):** Turns implicit routines into an explicit, editable group reference.

**Priority:** index 61.0 of 100, confidence 4/5, support 10 support unit(s) / 10 item(s) from 7 source(s).

**Score rationale:** Distinct supporting experiences = 4/5 (computed from corpus support units); User impact = 2/5 (analyst hypothesis (not a finding)); Relevance to seven-day full settlement = 3/5 (analyst hypothesis (not a finding)); Evidence quality = 4/5 (computed from first-hand units and source diversity); Product influenceability (within constraints) = 2/5 (analyst rubric under fixed project constraints).

**Constraint check:** Within constraints: make existing arrangements legible. Do not prescribe norms or nudge debtors.

**What would need to be true (unvalidated assumptions):**
- At least some group friction comes from members not knowing the arrangement.
- Groups can articulate and maintain their own expectations with light structure.
- Making expectations visible does not harden them against a member who wants earlier closure.

**Suggested experiment:** Test a lightweight, user-authored group agreement (who records, when the group settles) and observe whether it reduces 'who should pay?' questions in a group task. Check that it does not nudge individual debtors.

**Supporting evidence:** E004, E005, E008, E049, E050, E052, E054, E055, E058, E062 · sources: S001, S101, S103, S105, S106, S108, S110

**Counter-examples / nuance:**
- Qualifying or positive language: “worked surprisingly well”. — E005 (S001)
- Settlement timing is within 7 days for this item despite the theme. — E049 (S101)
- Qualifying or positive language: “the monthly settle day is 80% of it”. — E062 (S110)

**Research questions:**
- Which group norms accelerate settlement, and which merely postpone it?
- Who is expected to record, remind and absorb leftovers in each group?
- How are expectations set when a new member joins a group?

#### 7.9 Make timing mismatches visible without changing rails or extending credit
*OPP-cash_flow_constraints · Cash-flow constraints · index 41.0 · confidence 1/5 · 1 support units*

**Hypothesis (unvalidated):** If users can see when a balance was created and optionally share when they expect to settle, then timing mismatches can be discussed openly rather than mistaken for unwillingness — though the product cannot change pay cycles or provide credit.

**Mechanism (unvalidated):** Separates a known timing mismatch from a reliability judgement.

**Priority:** index 41.0 of 100, confidence 1/5, support 1 support unit(s) / 1 item(s) from 1 source(s).

**Score rationale:** Distinct supporting experiences = 1/5 (computed from corpus support units); User impact = 3/5 (analyst hypothesis (not a finding)); Relevance to seven-day full settlement = 4/5 (analyst hypothesis (not a finding)); Evidence quality = 1/5 (computed from first-hand units and source diversity); Product influenceability (within constraints) = 1/5 (analyst rubric under fixed project constraints).

**Constraint check:** Outside product control: no credit, no income-cycle changes and no payment-rail changes. Only transparency for a conversation is admissible, so influenceability is minimal.

**What would need to be true (unvalidated assumptions):**
- At least some delayed repayments reflect timing rather than intent.
- People are willing to state an expected settlement timing in advance.
- Visibility changes the payer's interpretation or course of action without becoming a reminder system.

**Suggested experiment:** Prototype an optional, user-entered 'expected to settle' note and test whether it reduces chasing and misattributed intent in scenarios. Do not add credit, instalments, due-date enforcement or automated reminders.

**Supporting evidence:** E011 · sources: S001

**Counter-examples / nuance:**
- Qualifying or positive language: “no problem”. — E011 (S001)

**Research questions:**
- How much of post-seven-day settlement is explained by pay cycles rather than intent?
- Do people communicate cash-flow constraints in advance, or discover them only when chasing?
- Which segments experience the sharpest mismatch between expense timing and payday?

**Scoring rubric**

| Dimension | Weight | How it is scored | Origin |
| --- | --- | --- | --- |
| Support | 0.2 | Support units: >=12 → 5; 7–11 → 4; 4–6 → 3; 2–3 → 2; 0–1 → 1. | Computed from corpus support units |
| Impact | 0.15 | Analyst hypothesis about how much the theme could affect whether an expense is fully settled within seven days. Not measured from the corpus. | Analyst hypothesis (unvalidated) |
| Relevance | 0.25 | Analyst hypothesis about how directly the theme concerns the seven-day full-settlement objective. Not measured from the corpus. | Analyst hypothesis (unvalidated) |
| Evidence quality | 0.2 | First-hand support units and source diversity: >=8 across >=3 sources → 5; >=5 across >=2 → 4; >=3 → 3; >=1 → 2; none → 1. | Computed from first-hand units and source diversity |
| Influenceability | 0.2 | Analyst rubric of what a product can change under the fixed constraints (no automated debtor reminders, no incentives, no payment-rail changes). Not a finding. | Analyst rubric under fixed constraints (unvalidated) |

_Confidence: round(0.6 × evidence_quality + 0.4 × support), clamped to 1–5. Weighted index: 20 × Σ(weight × score). With scores 1–5 and weights summing to 1, the index ranges from 20 to 100._

*[Method / definition]*

- No automated debtor reminders or nudges
- No monetary incentives, rewards or gamification
- No changes to UPI or payment mechanisms
- No exposure of personal financial information

## 8. AI Quality Evaluation, Limitations & Next Research

**[Method / definition]** Mode 6 tests whether the engine's three primary fields agree with human labels on a held-out set. The evaluator runs the real engine in an isolated in-memory database so benchmark examples never enter the main corpus. Each example is classified as **agreement** (timing, evidence type and theme set all exact), **partial** (timing exact, but evidence type or themes differ), **disagreement** (timing differs) or **error** (engine failure).

**[Method / definition]** **Bundled benchmark.** Held-out human-labelled benchmark (version 1.0). 22 real public comments and app-store reviews held out from the seed corpus. Each item has human labels for settlement timing, evidence type and behavioural themes, plus a rationale and a difficulty tag. A convenience sample, not a representative test set. Labels: Study author (single labeler). Replace with independent multi-annotator labels and adjudication before production use.. Engine mode during evaluation: deterministic_heuristic (LLM predictions used: 0).

**Headline agreement (denominator = number of labelled examples)**

| Field | Agreement | Rate | 95% Wilson interval |
| --- | --- | --- | --- |
| Settlement timing (primary outcome) | 22/22 | 100.0% | 85.1%–100.0% |
| Evidence type | 22/22 | 100.0% | 85.1%–100.0% |
| Theme set (exact) | 22/22 | 100.0% | 85.1%–100.0% |
| All three fields exact (agreement) | 22/22 | 100.0% | — |

_The Wilson interval shows how little a small sample can pin down even when observed agreement is high. It does not correct for selection bias or development-set tuning._

**Outcome mix: agreements, partials, disagreements, errors**

| Outcome | Examples | Share | Example IDs |
| --- | --- | --- | --- |
| Agreement (all three fields exact) | 22 | 100.0% | B01, B02, B03, B04, B05, B06, B07, B08, B09, B10, B11, B12, B13, B14, B15, B16, B17, B18, B19, B20, B21, B22 |
| Partial (timing exact, other field differs) | 0 | 0.0% | — |
| Disagreement (timing differs) | 0 | 0.0% | — |
| Error (engine failure) | 0 | 0.0% | — |

**Timing confusion matrix (rows = human labels, columns = engine predictions)**

| Gold ↓ / Engine → | Fast (0–1 day) | Within 7 days | After 7 days | Periodic by design | Unclear | Row total |
| --- | --- | --- | --- | --- | --- | --- |
| Fast (0–1 day) | 2 | 0 | 0 | 0 | 0 | 2 |
| Within 7 days | 0 | 2 | 0 | 0 | 0 | 2 |
| After 7 days | 0 | 0 | 4 | 0 | 0 | 4 |
| Periodic by design | 0 | 0 | 0 | 5 | 0 | 5 |
| Unclear | 0 | 0 | 0 | 0 | 9 | 9 |

_Rows are human labels; columns are engine predictions. Off-diagonal cells are the errors listed in the examples table._

**Agreement by difficulty tag**

| Difficulty | Examples | Timing | Evidence type | Themes exact | Outcome mix | Example IDs |
| --- | --- | --- | --- | --- | --- | --- |
| clear | 10 | 100.0% | 100.0% | 100.0% | agreement: 10 | B01, B02, B03, B05, B06, B07, B11, B12, B18, B21 |
| ambiguous | 5 | 100.0% | 100.0% | 100.0% | agreement: 5 | B04, B08, B09, B10, B13 |
| adversarial | 7 | 100.0% | 100.0% | 100.0% | agreement: 7 | B14, B15, B16, B17, B19, B20, B22 |

**Agreement by gold evidence type**

| Evidence type | Examples | Timing | Evidence type | Themes exact | Example IDs |
| --- | --- | --- | --- | --- | --- |
| First-hand experience | 16 | 100.0% | 100.0% | 100.0% | B01, B02, B03, B04, B05, B06, B07, B08, B09, B10, B11, B12, B14, B15, B20, B21 |
| Advice | 1 | 100.0% | 100.0% | 100.0% | B13 |
| Opinion | 4 | 100.0% | 100.0% | 100.0% | B16, B17, B18, B22 |
| Commenter / second-hand experience | 1 | 100.0% | 100.0% | 100.0% | B19 |

**[Direct evidence]** **Theme-level metrics (micro over example–theme pairs).** Precision 100.0%, recall 100.0%, F1 100.0% across 25 gold theme labels (true positives 25, false positives 0, missed 0); exact theme-set matches 22/22; macro Jaccard 100.0%.

**Theme-level agreement**

| Theme | Gold | Engine | TP | FP | FN | Precision | Recall |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Social discomfort | 1 | 1 | 1 | 0 | 0 | 100.0% | 100.0% |
| Cash-flow constraints | 2 | 2 | 2 | 0 | 0 | 100.0% | 100.0% |
| Forgetfulness | 1 | 1 | 1 | 0 | 0 | 100.0% | 100.0% |
| Incorrect expense records | 1 | 1 | 1 | 0 | 0 | 100.0% | 100.0% |
| Group expectations | 2 | 2 | 2 | 0 | 0 | 100.0% | 100.0% |
| Trust and accountability | 3 | 3 | 3 | 0 | 0 | 100.0% | 100.0% |
| Convenience and fewer transfers | 4 | 4 | 4 | 0 | 0 | 100.0% | 100.0% |
| Product friction | 11 | 11 | 11 | 0 | 0 | 100.0% | 100.0% |

**[Direct evidence]** The deterministic engine currently matches every bundled label on all three fields. No corrections are outstanding; the adversarial examples below remain the regression set for the rules that were hardest to get right, and a fresh unseen sample is needed for an unbiased score.

**[Direct evidence]** No corrected examples are outstanding for the current deterministic engine. The adversarial benchmark items (for example B14 'monthly balance' email, B15 'best part of a week' to enter expenses, B16 'at least 5 days up to weeks', B18 'recurring expenses every month' feature request, B22 'wait for a week or x weeks') remain the regression set for the rules that failed before revision; they are listed in Appendix B of the benchmark file and in docs/QUALITY_EVALUATION.md.

**Development log: before and after rule revision (same 22 examples)**

| Stage | Timing agreement | Evidence-type agreement | Theme sets exact | Outcome mix |
| --- | --- | --- | --- | --- |
| Initial deterministic rules (before error review; original benchmark labels) | 16/22 (72.7%) | 18/22 (81.8%) | 7/22 (31.8%) | 5 agreement / 11 partial / 6 disagreement / 0 errors |
| Revised deterministic rules (current; corrected labels, B16 changed advice → opinion) | 22/22 (100.0%) | 22/22 (100.0%) | 22/22 (100.0%) | 22 agreement / 0 partial / 0 disagreement / 0 errors |

_The benchmark was inspected between the two stages, and one gold evidence-type label (B16) was corrected from advice to opinion under the app-store convention. The second row is therefore a development-set fit and an upper bound; only a fresh, unseen, multi-labelled sample can estimate real accuracy._

**[AI interpretation]** **Instruction improvements carried forward.** These rules encode the failure modes found during development. They are already implemented in the deterministic analyzer; when an LLM provider is configured they are also the minimum instruction set the model's output is validated against.

**Instruction / rule improvements**

| ID | Instruction / rule | Why it matters | Benchmark examples |
| --- | --- | --- | --- |
| II-01 | Only assign settlement timing when the duration refers to money moving between people or out of the product. Entry limits, recording time, reminder/email cadence, subscription allowances, splitting frequency and feature-request cadences ('recurring rent every month') are decoys and must stay unclear. | Adversarial reviews and comments often contain a duration next to words like 'settlements', 'monthly' or 'a week' that describe something other than settlement. | B14, B15, B17, B18, B19, B20 |
| II-02 | If a duration range crosses the seven-day boundary, or an open-ended lower bound is seven days or less, label timing unclear. Never pick the nearer end of a range. | 'at least 5 days up to weeks' and 'wait for a week or x weeks' cannot be placed on one side of seven days. | B16, B22 |
| II-03 | Classify payout, withdrawal, refund and frozen-account delays by the stated delay itself, and describe them as payout or product delays. Never phrase them as a debtor paying late. | Several after-seven-day examples are delays in getting one's own money out of an app, not late repayment by a friend. | B03, B04, B05, B06, B08 |
| II-04 | Treat elapsed-time and expected-duration phrasing as durations: 'it's been a week', 'it'll take me three weeks', 'frozen for over a week'. Quote the verbatim span as timing evidence. | These phrasings state a real duration even though they lack 'within' or 'after'. | B04, B06, B08 |
| II-05 | A reconciliation verb (tally, compare, Venmo, settle, square up) tied to 'at the end of the month' or 'monthly' is periodic timing, not unclear. 'Every week/every month' alone is only periodic when it describes a settlement rhythm. | Monthly netting is a deliberate rhythm; the same words in a feature request or an unrelated activity are not. | B10, B11, B12, B13, B18 |
| II-06 | Evidence type depends on the channel and the speaker's stance: a first-person experience event is first_hand_experience; forum suggestions with no personal event are advice; app-store reviews with no experience event (complaints, feature requests, warnings) are opinion; third-person observations are commenter_experience. | App-store reviews and forum comments use different conventions; mixing them makes the evidence type inconsistent. | B01, B13, B16, B18, B19, B22 |
| II-07 | Only assign a behavioural theme when the text explicitly reports that problem. Short tactics or neutral descriptions with no complaint get no theme; do not infer a problem from a payment method or a frequency. | Theme precision matters more than coverage: false positives inflate support counts for opportunities. | B01, B02, B15, B19 |
| II-08 | Do not infer unwillingness, irresponsibility or dishonesty from a delayed or missing payment. Cash-flow statements are timing mismatches; 'freeload' or 'scam' language is the author's trust framing, quoted as such. | The brief forbids treating delayed repayment as unwillingness to pay. | B07, B20, B22 |
| II-09 | Every timing phrase, theme cue and behaviour quote must be verbatim text from the submitted excerpt. Never rewrite, paraphrase or supply a quote that is not present. | Validation rejects non-verbatim evidence; silent paraphrasing breaks traceability. | — |
| II-10 | When settlement context is ambiguous or absent, leave timing unclear and record the basis ('no timing signal', 'open / unsettled without duration', 'vague delay without duration') instead of guessing. | Unclear is an honest label and keeps timing counts from being inflated. | B21, B22 |

**[Direct evidence]** **Human validation status (Mode 5).** 0 of 66 evidence items have been human-validated; 0 changed at least one automatic label (timing, evidence type or themes). No human edits have been recorded yet, so all corpus labels are automatic. Human edits change the final labels used by patterns and opportunities; the original automatic analysis stays in auto_json and can be restored.

*[Method / definition]*

- Convenience sample, not a representative one: public threads and reviews are self-selected and skewed towards complaint and advice-giving. Shares and counts describe the loaded corpus only and are never market rates.
- The bundled benchmark has 22 examples labelled by a single labeler; no inter-annotator agreement was measured, and the labeler also designed the rules.
- The benchmark was inspected during rule development: post-revision agreement (22/22 on all three fields) is a development-set fit and an upper bound, not an unbiased estimate of accuracy on unseen text.
- Cue-based themes are not sentiment- or negation-aware. Patterns can pick up a word used positively, hypothetically or in a feature request; some false positives were found and fixed during development, and others are likely to remain.
- Role extraction defaults to unknown for many items (50 of 65 support units are 'not stated'); role-based analysis is therefore limited.
- Timing is extracted only from explicit wording. Vague delays, open-ended ranges and decoy durations are left unclear by design, which understates how much timing experience is described but not measurable from text.
- No causal identification: theme support and co-occurrence with after-seven-day timing do not show that a theme causes delay. Explicit reasons are the author's verbatim causal clauses, not validated causes.
- Opportunity scores mix computed support with analyst-assigned impact, relevance and influenceability; different weights or judges would change the ranking.
- The corpus is English-language and dominated by Hacker News, US/UK/India app-store reviews for expense-splitting apps and curated Reddit excerpts. Informal chat, quiet routine settlement and non-English markets are under-represented.
- The optional LLM refinement layer is validated by code and unit tests, but no provider is configured in this environment, so live LLM outputs were not exercised; the bundled runs use the deterministic analyzer.
- Source pages can change or disappear; each source row keeps its URL and retrieval date so claims can be re-checked.

**Next research plan**

| # | Research question | Why it matters | Proposed method | Segment / channel | What would change our mind |
| --- | --- | --- | --- | --- | --- |
| RQ1 | How fast do shared expenses actually settle, and what share is fully settled within seven days? | There is no denominator in public feedback; the engine cannot compute a settlement rate. | Structured survey plus a two-week settlement diary with timestamps recorded by consenting participants (no bank credentials or private financial data). | Friends, roommates, couples, travel groups | If most expenses settle within 7 days already, the size of the opportunity shrinks. |
| RQ2 | Which frictions convert into delays beyond seven days rather than mere complaints? | Theme support is not causal; frustration without delay would mislead prioritisation. | Settlement diary linked to follow-up interviews; compare episodes that closed within 7 days with those that did not. | Roommates, travel groups, colleagues | If record errors or awkwardness rarely delay payment, deprioritise those opportunities. |
| RQ3 | How do UPI-first groups in India coordinate and settle shared expenses? | The bundled corpus is dominated by US-centric apps and rails; UPI is barely mentioned, yet it is central to the brief's ecosystem. | Qualitative interviews and journey mapping in an Indian context (friends, roommates, travel groups), covering UPI requests, WhatsApp coordination and cash. | Indian friends, roommates, travel groups, families | If instant rails remove payout friction, product-friction hypotheses may not transfer; new India-specific opportunities may appear. |
| RQ4 | How do WhatsApp and informal groups decide who records, who asks and when settlement happens? | Norms are the least product-controllable theme and are poorly captured in public text. | Group interviews or scenario-based sessions with existing groups; review how a balance is raised and closed. | Friends, families, colleagues | If norms dominate timing independent of tools, product leverage is lower than the opportunity index suggests. |
| RQ5 | Does a neutral settlement-status or record-transparency view shorten time-to-settlement without reminders or incentives? | The top opportunity hypotheses (product friction, records) are plausible but untested. | Prototype test followed by a small pilot measuring time-to-closure and comprehension; no automated nudges, rewards or rail changes. | All segments | If time-to-closure does not move, the hypothesis is falsified regardless of how intuitive it seems. |
| RQ6 | How reliable are the labels and rules on a fresh unseen sample? | The current benchmark is small, single-labelled and development-inspected. | Multi-annotator labelling (at least two independent labelers plus adjudication) of a new random public sample; report Cohen's κ and fresh engine agreement; compare deterministic vs LLM-assisted outputs. | Methods | Fresh agreement may be much lower than 22/22; that number should replace the development result in any external claim. |
| RQ7 | How often do cash-flow timing mismatches delay settlement, and how do groups communicate them? | Cash-flow constraints are almost absent from the corpus and outside product control, yet they separate timing from unwillingness. | Survey with pay-cycle questions and interviews about how constraints are communicated in advance. | Colleagues, friends, couples | If timing mismatches are frequent and openly communicated, a lighter conversation aid may matter more than record features. |

_These are proposals for primary research, prioritised so that the biggest unknowns (actual settlement rates, causal links, UPI-first context, label reliability) are addressed first._

*[Method / definition]*

- Re-run and publish the benchmark on a fresh unseen sample with independent labelers before quoting any accuracy figure externally.
- Use Mode 5 to human-validate a stratified sample of the corpus (timing-labelled items first, then one item per theme) and record disagreements as regression tests.
- Ingest additional public sources for the thinnest areas (UPI/India context, cash-flow constraints, families) through Mode 1 · Evidence ingestion (or the guarded ingestion API), keeping source type and URLs traceable.
- Configure an LLM provider key only in the environment (never in the browser or database) to exercise the validated refinement layer, and compare its outputs against the deterministic baseline on the same labelled set.

---

## Appendix A. Source ledger

Every public source used by the engine, with its stable ID, URL, platform, type and the number of evidence items drawn from it. Author handles are hashed and never shown.

**Sources**

| ID | Platform | Title | Type | Published | Evidence items | URL | Notes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| S001 | Hacker News | Ask HN: How do you get people to pay you back? Tools? | Public forum thread | 2015-06-26 | 12 | https://news.ycombinator.com/item?id=9785083 | Public discussion with multiple distinct first-hand workplace, roommate and friend-group experiences. |
| S002 | Hacker News | Show HN: IOU – Split shared expenses | Public forum thread | 2019-08-21 | 3 | https://news.ycombinator.com/item?id=20755844 | Comments on a shared-expense app launch; includes travel, couples, roommates and product-friction accounts. |
| S003 | Hacker News | Show HN: Ledger – Know whose turn it is to pay | Public forum thread | 2017-05-26 | 1 | https://news.ycombinator.com/item?id=14425403 | Founder account; potential promotional bias, treated as first-hand but not independent research. |
| S004 | Hacker News | Ask HN: What Are You Working On? (December 2025) | Public forum thread | 2025-12-15 | 1 | https://news.ycombinator.com/item?id=46264491 | Family-expense spreadsheet account in a general work thread. |
| S005 | Hacker News | GroupMe: Split the Bill | Public forum thread | 2013-03-07 | 2 | https://news.ycombinator.com/item?id=5339688 | Housemate payment behaviours and debate about cash versus apps. |
| S006 | Hacker News | Divide Your Rent Fairly | Public forum thread | 2014-04-29 | 3 | https://news.ycombinator.com/item?id=7666501 | Includes a Splitwise co-founder comment (product documentation) plus user concerns about debt simplification and trust. |
| S007 | Hacker News | Thanks to Venmo, We Now All Know How Cheap Our Friends Are | Public forum thread | 2017-07-23 | 3 | https://news.ycombinator.com/item?id=14833269 | Payment-app habits, including India-specific Paytm/Splitwise context. |
| S008 | Hacker News | What happened to Mint? | Public forum thread | 2020-01-23 | 1 | https://news.ycombinator.com/item?id=22127845 | Splitwise used for group parties; end-of-event settlement. |
| S009 | Hacker News | The most effective debt collecting email I ever wrote | Public forum thread | 2009-02-02 | 1 | https://news.ycombinator.com/item?id=462259 | Comment about small charges, forgetting and non-malicious non-payment. |
| S010 | Hacker News | The Next Generation Bends Over | Public forum thread | 2009-09-18 | 1 | https://news.ycombinator.com/item?id=829502 | Comment distinguishing a month's rent (amount) from a month (duration). |
| S101 | Reddit · r/AskIndia | Few friends haven't paid and cleared their Splitwise for a while. How to politely get… | Public forum thread | 2024-10-21 | 3 | https://www.reddit.com/r/AskIndia/comments/1g8msmf/few_friends_havent_paid_and_cleared_their/ | Public thread; excerpts captured from public search results. Multiple commenters in one discussion, so default counting is by discussion unless distinct… |
| S102 | Reddit · r/ynab | Venmo/Splitwise transactions driving me crazy | Public forum thread | 2021-07-08 | 1 | https://www.reddit.com/r/ynab/comments/oga0dp/venmosplitwise_transactions_driving_me_crazy/ | Roommate bills, YNAB reconciliation and payments that take up to a week. |
| S103 | Reddit · r/roommates | Splitwise is driving me insane - anyone else? | Public forum thread | 2025-06-29 | 1 | https://www.reddit.com/r/roommates/comments/1lni3v1/splitwise_is_driving_me_insane_-_anyone_else/ | Roommate expense entry errors, reminders and a two-week electricity-bill repayment. |
| S104 | Reddit · r/Frugal | For those of you with roommates, how do you manage shared expenses? | Public forum thread | 2021-10-11 | 1 | https://www.reddit.com/r/Frugal/comments/q65xv8/for_those_of_you_with_roommates_how_do_you_manage/ | Trip and roommate batching example. |
| S105 | Reddit · r/budget | How do you track shared bills as a couple so no one forgets? Apps/tools? | Public forum thread | 2025-12-01 | 1 | https://www.reddit.com/r/budget/comments/1pb9246/how_do_you_track_shared_bills_as_a_couple_so_no/ | Couple using manual entry and month-end settlement. |
| S106 | Reddit · r/CanadaPersonalFinance | Not married couple finance splitting | Public forum thread | 2026-06-26 | 1 | https://www.reddit.com/r/CanadaPersonalFinance/comments/1ugbwmu/not_married_couple_finance_splitting/ | Couple using an Excel sheet and one month-end e-transfer. |
| S107 | Reddit · r/copilotmoney | Budgeting with Splitwise | Public forum thread | 2025-01-15 | 1 | https://www.reddit.com/r/copilotmoney/comments/1i262h8/budgeting_with_splitwise/ | Couple settling every couple of months; budgeting friction. |
| S108 | Reddit · r/Chennai | How to ask your friends to pay back? | Public forum thread | 2022-07-19 | 3 | https://www.reddit.com/r/Chennai/comments/w2nlqy/how_to_ask_your_friends_to_pay_back/ | India-based advice and spreadsheet/Splitwise workarounds. |
| S109 | Reddit · r/UKPersonalFinance | What is the best way to open a shared bank account with partner? | Public forum thread | — | 1 | https://www.reddit.com/r/UKPersonalFinance/comments/1w45ikl/what_is_the_best_way_to_open_a_shared_bank/ | Advice comment only; publication date not captured. |
| S110 | Reddit · r/roommates | How do you keep track of shared expenses with roommates? | Public forum thread | 2026-06-20 | 2 | https://www.reddit.com/r/roommates/comments/1uaoqdp/how_do_you_keep_track_of_shared_expenses_with/ | Monthly totalling; includes a commenter who discloses building a receipt app. |
| S201 | Apple App Store · Splitwise (US) | Splitwise — public App Store reviews (United States) | App-store review feed | — | 8 | https://apps.apple.com/us/app/splitwise/id458023433 | Each evidence item is one public review identified by Apple's review id; reviewer handles are hashed and never stored. |
| S202 | Apple App Store · Splitwise (India) | Splitwise — public App Store reviews (India) | App-store review feed | — | 3 | https://apps.apple.com/in/app/splitwise/id458023433 | India storefront reviews; includes UPI/Google Pay/PhonePe/WhatsApp mentions. |
| S203 | Apple App Store · Splitwise (UK) | Splitwise — public App Store reviews (United Kingdom) | App-store review feed | — | 1 | https://apps.apple.com/gb/app/splitwise/id458023433 | Contains a recording-delay statement that must not be classified as settlement timing. |
| S204 | Apple App Store · Tricount (US) | Tricount — public App Store reviews (United States) | App-store review feed | — | 5 | https://apps.apple.com/us/app/tricount-split-settle-bills/id349866256 | Competitor reviews; calculation trust, disputes, partial payments and netting. |
| S205 | Apple App Store · Settle Up (US) | Settle Up — public App Store reviews (United States) | App-store review feed | — | 2 | https://apps.apple.com/us/app/settle-up-group-expenses/id737534985 | Competitor reviews; spreadsheet workaround and settled-balance confusion. |
| S301 | Splitwise Blog | Using Splitwise for group travel | Product documentation | 2011-08-18 | 1 | https://blog.splitwise.com/2011/08/18/using-splitwise-for-group-travel | Company blog describing an internal travel workflow. Product documentation, not independent user research. |
| S302 | Splitwise Help Center | How can I manage recurring expenses? | Product documentation | — | 1 | https://kb.splitwise.com/balances-and-expenses/how-can-i-manage-recurring-expenses | Product documentation; posting time of recurring expenses is not a user settlement duration. |
| S401 | Prototypr | Splitwise: A UX case study | Secondary research | 2017-10-11 | 2 | https://prototypr.io/news/splitwise-a-ux-case-study | Secondary UX case study. Findings are not representative of the market and are kept separate from first-hand evidence. |

---

## Appendix B. Evidence ledger

Every evidence item in the loaded corpus, with its final labels (after any human validation) and a short excerpt. Full text and automatic analysis are available in Mode 2 · Classification and Mode 5 · Evidence validation. Human validation of labels is not validation of the underlying claim.

**Evidence**

| ID | Source | External ID | Timing | Evidence type | Themes | Segment | Human-validated | Excerpt |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| E001 | S001 | 9785083 | Unclear | First-hand experience | Trust and accountability | colleagues | no | Example scenario: Recently a bunch of us at the office were all craving pizza for lunch, and so we decided to put in an order for about 12… |
| E002 | S001 | 9786528 | Unclear | Opinion | Forgetfulness | colleagues | no | No it wasn't like that, it was just a chill thing we all did one day, and I don't think anyone was trying to short anyone else. I can… |
| E003 | S001 | 9785928 | Unclear | First-hand experience | Social discomfort, Trust and accountability | unknown | no | We used to use a tracking/shame trello board (unpayed/paid/verified columns). The debts sometimes took a long time to be paid, but nothing… |
| E004 | S001 | 9785952 | Unclear | First-hand experience | Social discomfort, Group expectations, Trust and accountability | colleagues | no | That's strange because when we do this, the person who initially paid usually ends up with more cash back after everyone else repays.… |
| E005 | S001 | 9786230 | Unclear | First-hand experience | Incorrect expense records, Group expectations, Trust and accountability | roommates | no | I used to live with 3 roommates and we kept a spreadsheet in google docs of who paid for what (bills, shared groceries, etc.) The… |
| E006 | S001 | 9786235 | Unclear | First-hand experience | Forgetfulness | unknown | no | 1. I take a picture of the restaurant bill, in case my memory is obstructed by alcohol.  2. Bill people using Venmo. Email then the… |
| E007 | S001 | 9786129 | Unclear | Advice | Social discomfort, Trust and accountability | colleagues | no | Send out and email to the entire office listing the people you still need money from. Then send another one the next week with the one or… |
| E008 | S001 | 9786204 | Unclear | First-hand experience | Group expectations, Convenience and fewer transfers | unknown | no | We just take turns paying - it avoids all the micromanagement of getting each dollar back from everybody. Everyone has a big bill once in… |
| E009 | S001 | 9785894 | Unclear | First-hand experience | Convenience and fewer transfers | friends | no | My friends all use Venmo. I paid for lunch once so I'd have some credit in their system. Then I use that for future lunches. |
| E010 | S001 | 9786336 | Unclear | First-hand experience | Product friction | roommates | no | We use it in my apartment (we are 4 dudes living together) and it works great. But you can't expect everyone at work to install it. |
| E011 | S001 | 9785824 | Unclear | Advice | Cash-flow constraints | colleagues | no | Cash in hand before ordering. No money, no food. If it were an order of less than $50 total, then no problem. But more than that and you… |
| E012 | S001 | 9785813 | Unclear | Opinion | Convenience and fewer transfers | roommates | no | Splitwise works especially well for groups that share bills regularly, e.g. roommates. Recurring bills and email reminders are especially… |
| E013 | S002 | 20758388 | Unclear | First-hand experience | Social discomfort | friends | no | I know it's been mentioned but Splitwise is an AMAZING app/webapp. I've used it with friends on vacation (uber rides, hotel/airbnb,… |
| E014 | S002 | 20758282 | Unclear | First-hand experience | Convenience and fewer transfers | unknown | no | I used SettleUp for a while, for writing down food expenses (small amounts, frequent, and different amounts per person) It was such a… |
| E015 | S002 | 20772823 | Unclear | First-hand experience | Product friction | travel_groups | no | I've used splitwise a few times for large group activities and really struggled with the UX every time. The most frequent problem happens… |
| E016 | S003 | 14427901 | Unclear | First-hand experience | Social discomfort, Product friction | friends | no | Hi everyone, I am the creator of Ledger. We are part of YC Startup School - Founder Track. I built Ledger because I wanted an easy way to… |
| E017 | S004 | 46270986 | Unclear | First-hand experience | Trust and accountability | families | no | Back in 2019 I created a Google Spreadsheet titled "family debts" that allows my family (4 siblings and my parents) to record when we owe… |
| E018 | S005 | 5350131 | Unclear | Opinion | Social discomfort, Forgetfulness | roommates | no | Not sure why you're so insistent this is a non-problem (to the point of implying that I or my housemates have personality issues, much… |
| E019 | S005 | 5345245 | Periodic by design | First-hand experience | Convenience and fewer transfers | roommates | no | Back in the dark ages my roommates and I just kept a running tally of who owes what on the whiteboard. Kinda nice because you can use… |
| E020 | S006 | 7666703 | Unclear | First-hand experience | Convenience and fewer transfers | roommates | no | If you often split the bill on anything Rent/Utilities/Drinks/etc you should check out Splitwise [0]. They have a Web/iOS/Android apps and… |
| E021 | S006 | 7666898 | Unclear | First-hand experience | Trust and accountability | friends | no | > if person A owes $10 to person B and person B owes $10 to person C then Splitwise will report that person A owes person C $10. What… |
| E022 | S006 | 7667844 | Unclear | Product documentation | Trust and accountability, Convenience and fewer transfers | friends | no | Jon from Splitwise here. Yep - we don't include interest rates or try to price debt transfers, because we want to keep things casual. The… |
| E023 | S007 | 14835566 | Unclear | First-hand experience | — | friends | no | They've recently added support for settling via Paytm (which is the most popular mobile wallet in India) and I believe they also support… |
| E024 | S007 | 14834033 | Unclear | Advice | Convenience and fewer transfers | friends | no | If you end up with a running tally of bills (either splitting or alternating or what have you), I'd recommend SplitWise to keep track of… |
| E025 | S007 | 21518177 | Periodic by design | Commenter / second-hand experience | Convenience and fewer transfers | unknown | no | Youve been able to press the $ since 2015 to send money in group chats. What it doesnt do that would be even better is include a clone of… |
| E026 | S008 | 22130181 | Unclear | First-hand experience | — | friends | no | Splitwise might work for you. I've used it for parties that multiple people contribute to. Everyone just adds what they've spent and at… |
| E027 | S009 | 462345 | Unclear | First-hand experience | Forgetfulness | unknown | no | Interesting as it introduces the emotional side into it and re-inforces that the person believes the relationship to be something of… |
| E028 | S010 | 830923 | Unclear | First-hand experience | — | friends | no | False dichotomy. You don't have to say "we're not friends if you don't pay me back" but you can still want to be repaid. Who here hasn't… |
| E029 | S201 | 14925792316 | Unclear | First-hand experience | — | travel_groups | no | Went on a group vacation…kept track of everything and we didn’t have to worry. Even kept track in different currencies. We just settled at… |
| E030 | S201 | 14914408411 | Unclear | First-hand experience | Convenience and fewer transfers, Product friction | travel_groups | no | We use this app for our group trips and it’s great at keeping track of different expenses. We use it to track receipts from dinners,… |
| E031 | S201 | 14924855005 | Unclear | First-hand experience | Product friction | travel_groups | no | App was awesome for settling up expenses from a trip or group gift. Now that you have to use their awful debit card or link your bank… |
| E032 | S201 | 14886643797 | Within 7 days | First-hand experience | Product friction | unknown | no | It’s been almost 5 days still money not deposited |
| E033 | S201 | 14781314139 | After 7 days | First-hand experience | Product friction | unknown | no | Splitwise worked great for many years. There’s a new feature called Splitwise pay where people paid directly in the app. Don’t sign up for… |
| E034 | S201 | 14841642959 | Unclear | Opinion | Social discomfort, Forgetfulness, Product friction | friends | no | This is a great app but should send auto reminders if a payment isn’t settled. It’s awkward to have to remind a friend or be reminded by a… |
| E035 | S201 | 14739881141 | Unclear | First-hand experience | Product friction | unknown | no | Constantly sends notifications to “settle up” or check my balance when there’s literally zero settlements. It does what it needs to do but… |
| E036 | S201 | 14699831989 | Unclear | First-hand experience | Convenience and fewer transfers | families | no | You can’t prevent paying for things in the mean time and have it reimbursed at a later time, especially when it comes to family expenses.… |
| E037 | S202 | 13992217319 | Unclear | First-hand experience | Product friction | unknown | no | The worst app. I thought for the split clear it will redirect to google pay or phone pe it does not do that and i have to call them and… |
| E038 | S202 | 14075491325 | Unclear | Opinion | Product friction | unknown | no | Why no UPI, credit card option to pay it |
| E039 | S202 | 13349242539 | Unclear | First-hand experience | — | unknown | no | Have been using for almost twelve years now. Makes shared finances so much easier to manage. App experience is also user… |
| E040 | S203 | 14649487829 | Unclear | Opinion | Product friction | travel_groups | no | After 3-4 expenses they want you to pay. This used to be a good app for group trips, now it’s the most pointless app- how can you split… |
| E041 | S204 | 14678432749 | Unclear | First-hand experience | Disagreements, Trust and accountability | unknown | no | Settlement apps just have a hard time explaining how exactly the calculations are done, and unfortunately Tricount is no different. We’re… |
| E042 | S204 | 13346784971 | Unclear | Opinion | Incorrect expense records, Product friction | unknown | no | How does this app average 4.9? While it shows the balance of who owes what, it doesn’t show any detail. It’s impossible to ask for… |
| E043 | S204 | 14204221523 | Unclear | First-hand experience | Incorrect expense records, Product friction | unknown | no | I did a sanity check with the initial expenses we had in our group, they were not correct!   Because we only had a few expenses I did it… |
| E044 | S204 | 14802958442 | Unclear | First-hand experience | Product friction | friends | no | Love the app, it has replaced SplitWise for me and it’s wayyyy better than Venmo’s groups! Multi currency is amazing.   One feature I… |
| E045 | S204 | 12232689965 | Unclear | First-hand experience | — | unknown | no | I really like how easy to use the app is but I would like to see some improvements. I am not a big fan of the auto-calculation of… |
| E046 | S205 | 11857631188 | Unclear | First-hand experience | Incorrect expense records, Product friction | travel_groups | no | I tried the free version of this app on a trip with three other people, and the app doesn’t even give you individualized debts.  I ended… |
| E047 | S205 | 11373512253 | Unclear | First-hand experience | Product friction | roommates | no | Worked great until it didn’t. With the free version, I was able to add and settle debts, just had to watch a few ads.   Suddenly, I go to… |
| E048 | S101 | post | Unclear | First-hand experience | Social discomfort, Trust and accountability, Product friction | friends | no | I have a huge friend circle. For any payment splitting, tracking and settlement, we use Spltwise.  I am a kind of person who generally… |
| E049 | S101 | lt0khgh | Within 7 days | Advice | Group expectations | unknown | no | Next time, make sure you settle up within a week. Anything more, and they forget all the fun they had and only remember you asking them… |
| E050 | S101 | lt0vzmb | Unclear | Advice | Group expectations | unknown | no | If you guys have a common WhatsApp group, just put the message there that guys please clear up the splitwise debts, need the money! I… |
| E051 | S102 | post | Within 7 days | First-hand experience | Incorrect expense records, Convenience and fewer transfers, Product friction | roommates | no | But these transactions have been absolutely driving me crazy because Splitwise simplifies debts, which makes it hard to track which Venmo… |
| E052 | S103 | post | After 7 days | First-hand experience | Forgetfulness, Incorrect expense records, Group expectations, Convenience and fewer transfers, Product friction | roommates | no | We use Splitwise, and it helps... kind of.  Every time someone pays for something, they’re supposed to add it to the app. Except half the… |
| E053 | S104 | hgabg12 | Periodic by design | First-hand experience | Convenience and fewer transfers | travel_groups | no | Agree with split wise. I’ve used it for trips woth people and the nice feature is it does all the math for you so instead of transferring… |
| E054 | S105 | post | Periodic by design | First-hand experience | Group expectations, Convenience and fewer transfers, Product friction | friends | no | I love splitwise for this, it has everything you need. But it’s not automatic, if it’s not a scheduled transaction then you have to input… |
| E055 | S106 | otzl6ol | Periodic by design | First-hand experience | Group expectations, Convenience and fewer transfers | couples | no | I make slightly more than my partner so we split 53/47. We just have an excel sheet and put in all the shared expenses and who paid it and… |
| E056 | S107 | post | Periodic by design | First-hand experience | Convenience and fewer transfers | couples | no | My wife and I use Splitwise to share transactions. Is there anyway to account for that with Copilot? We usually only settle up every… |
| E057 | S108 | comment-spreadsheet | Unclear | First-hand experience | Social discomfort | unknown | no | I usually end up paying and make a google sheet and send it to everyone with how much they have to pay. Add paid to the next column if… |
| E058 | S108 | igr8brc | Periodic by design | Advice | Group expectations | friends | no | Use Splitwise app.. invite your friends to the app and make them know how much they owe..  Make it a habit to log your spendings as a… |
| E059 | S108 | igrvaid | Unclear | Advice | Social discomfort | friends | no | I get a sense from your message that you guys don’t hang out too often and they aren’t quite your “friends” yet. Speak to that one friend… |
| E060 | S109 | comment-advice | Periodic by design | Opinion | Convenience and fewer transfers | unknown | no | SplitWise to keep a running tally of bills/groceries/outgoings etc throughout the month and settle it at the end of the month. easiest way… |
| E061 | S110 | osr12j7 | Unclear | First-hand experience | Convenience and fewer transfers | travel_groups | no | We used Splitwise, and would total it up every month. We used it on trips with multiple people. If there’s a difference at the end of the… |
| E062 | S110 | ot1yu0i | Periodic by design | First-hand experience | Disagreements, Incorrect expense records, Group expectations, Convenience and fewer transfers | roommates | no | two things actually helped: a fixed settle day, like the monthly totalling someone mentioned above, and a photo of the receipt so there's… |
| E063 | S301 | group-travel | Unclear | Product documentation | Forgetfulness, Convenience and fewer transfers | travel_groups | no | Once one of us enters the expense on the site (say, a grocery run), we just forget about it until the end of the trip. Kara loves how the… |
| E064 | S302 | recurring-expenses | Unclear | Product documentation | — | unknown | no | Recurring expenses post within the same hour they were originally added. Unless you stop them or remove an involved group member from the… |
| E065 | S401 | study-payments-1 | Unclear | Secondary research | Forgetfulness | unknown | no | Payment through the app is still not commonly used because users always make cash payments and then forget to ‘Settle up’ in the app. |
| E066 | S401 | study-reminders-2 | Unclear | Secondary research | Product friction | unknown | no | The reminder is sent as an e-mail to the registered e-mail ID. During the user study, it was pointed out that not everybody checks their… |

---

*Generated by Shared Expense AI Discovery Engine — A traceable discovery engine for seven-day shared-expense settlement. Public convenience sample only; not a market study.*

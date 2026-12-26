# Initial Research Findings — Public Evidence (India Shared-Expense Study)

**Status:** initial synthesis, written 2026-12-24. Covers **all three candidate products** (Splitwise, Google Pay, PhonePe) because the product has not been chosen yet. This is an intermediate research note feeding the PM case submission — it is **not** the hand-labelled golden set, the primary research, or the final deck.
**Evidence base:** [`data/research_corpus.json`](../data/research_corpus.json) — **2,229 evidence items from 73 public sources** (9,080 raw items fetched/captured). Collection method, funnel, screening rules, privacy handling and bias register: [`RESEARCH_DATA.md`](RESEARCH_DATA.md). Tabular versions of every source family (workbook + CSVs + schemas): [`data/research_tables.xlsx`](../data/research_tables.xlsx) and [`RESEARCH_TABLES.md`](RESEARCH_TABLES.md) (KF1–KF8 and Q1–Q9 are also available there as tables). Engine documentation: [`METHODOLOGY.md`](METHODOLOGY.md), [`QUALITY_EVALUATION.md`](QUALITY_EVALUATION.md). **Golden set (added 2026-12-25, product locked to Splitwise):** [`GOLDEN_SET_EVALUATION.md`](GOLDEN_SET_EVALUATION.md) — 22 items from this corpus (13 random + 9 targeted), labels AI-drafted then confirmed as drafted by the study author on 2026-12-25, results, rejected/corrected AI-output cards; review record in [`GOLDEN_SET_REVIEW_SHEET.md`](GOLDEN_SET_REVIEW_SHEET.md).

---

## 1. How to read this document

Every claim below carries one of three labels:

| Label | Meaning |
|---|---|
| **Direct evidence** | What a named source actually says, quoted or closely paraphrased, with an `[RE-xxxxxxxx]` evidence ID and its `RSxxx` source ID. IDs are content hashes and resolve in `data/research_corpus.json`; Appendix A indexes every ID cited in this document. |
| **AI interpretation** | Analyst synthesis across sources. It is a reading of the evidence, not something any source asserts. It must be labelled as interpretation in the deck. |
| **Hypothesis** | An untested, falsifiable proposition for primary research (survey / interviews) or the MVP test. H1–H12 are consolidated in §8. |

Rules applied throughout:

1. **No rates, prevalence or shares.** The corpus is a convenience/purposeful sample of public posts, reviews and articles. It cannot estimate how often people settle within 7 days, what share of Indian users use any product, or which product is “best”. Statements like “most friends pay in weeks” are one Redditor’s impression, not a measured frequency.
2. **Quotes are verbatim excerpts** (original spelling, typos, Hinglish/Tamil kept; typographic quotes/dashes normalised to straight forms; `…` marks a cut). “Some / many / few” inside a quote are the speaker’s words.
3. **Self-selection and complaint bias are severe.** App-review feeds are complaint-heavy (49.4% of the included Splitwise reviews are 1★); Reddit threads were discovered by searching for problems with splitting/settling; unhappy or burdened people post more than quiet settlers. People who never log expenses, never post, or settle silently without conflict are largely absent.
4. **First-hand vs secondary.** `news_article` and `product_blog` items (140, all `secondary_source`) are reported claims or commercially interested content — never counted as first-hand evidence. When cited they are explicitly attributed. Competitor-blog statistics quoted here are **their claims**, unverified by this study.
5. **Two sources are flagged as not clearly India-specific** and are used only as context, never for India-specific claims: **RS068** (r/Travel_Hack, US-dollar amounts) and **RS023** (YouTube 50/50 couples video, US salary figures). Each use is marked.
6. **Nothing here is a finding of cause.** People’s stated reasons are evidence of what they say, not proof that X causes faster settlement.
7. **Preliminary screening.** Inclusion used a deterministic keyword screen that has not been hand-verified per item; see `RESEARCH_DATA.md` §5. This is one reason the hand-labelled golden set is still needed before any counts are quoted in the deck.
8. **Not the brief.** The Part 1 questions are answered qualitatively below; primary research (survey + 5–6 interviews), the deployed MVP and the 10-slide deck are separate, later work.

---

## 2. Evidence base at a glance

| Measure | Value |
|---|---:|
| Raw items fetched / captured | 9,080 |
| Included evidence items | 2,229 |
| Sources in ledger / contributing ≥1 item | 73 / 59 |
| First-hand public items / secondary-source items | 2,089 / 140 |
| App reviews (India) | 1,819 — Splitwise 1,795 (Play 1,259, Apple 536); Google Pay 19 (Play 16, Apple 3); PhonePe 5 (Play 2, Apple 3) |
| Reddit | 33 threads captured, 31 contributing — 257 items (31 posts + 226 comments), 850 raw items |
| YouTube | 20 videos selected, 8 contributing — 13 top-level comments, 112 raw |
| Articles / blogs | 14 sources — 140 included paragraphs (Mint, Indian Express + 12 commercial product/competitor blogs) |

Family × product-scope (mention-based, **not** a usage measure): Reddit 257 items = 143 product-agnostic, 95 mentioning Splitwise, 10 Google Pay, 3 PhonePe, 6 multi-product; articles 140 = 124 agnostic, 10 Splitwise, 1 Google Pay, 5 multi-product; all items: Splitwise-scope 1,900, product-agnostic 278, Google Pay 30, multi-product 11, PhonePe 10.

**What the evidence is good for:** rich qualitative vocabulary on *why* people log, *what happens* between logging and settling, social meanings of asking for money, group-type differences, trust/verification practices, and product friction.  
**What it is not good for:** any quantitative estimate, product share, settlement rate, or comparison of product satisfaction.

---

## 3. Eight key findings

### KF1. Recording is not settling — the 7-day metric is decided after logging, and logging itself is often delayed
**Direct evidence.** Users value a shared written record but do not treat it as payment or as a guarantee: “there's a written record of the money owed. It's not a guarantee tool. But at least it's a nudging tool.” [RE-2d57f8ba, RS070] and the app “doesn't pay you money automatically, friends still need to be chased for clearing their dues.” [RE-c70fe6a4, RS070]. The record is often created late: a trip group “took us 2 days after the trip to just add everything” [RE-73c140e3, RS055]; another user says Splitwise’s daily entry cap makes multi-transaction logging “a headache” [RE-d2b19234, RS050] and another became “too lazy to actually calculate and add to splitwise” [RE-7511f73f, RS050]. People also keep parallel records — a Numbers/Excel file [RE-14ed0501, RS069], a pen and the bill [RE-87b8207a, RS072], UPI screenshots on WhatsApp [RE-378a8fce, RS069], or a custom-built tool [RE-9941b0c7, RS056]. And clearing often follows a rhythm rather than the expense: “monthly once settle pannuvom” [RE-e553e6f9, RS042], month-end or salary day [RE-850cbdfa, RS072], weekly [RE-71f9d7eb, RS041], end of trip [RE-b08c07fc, RS066], or quarterly leftovers with simplify-debt [RE-89c47f9c, RS070].

**AI interpretation.** The period between adding and settling contains three distinct clocks that must not be conflated: (a) *logging lag* — the expense is entered hours or days after it happened; (b) *clearing cycle* — when the group intends to clear (weekly, month-end/salary, end of trip, quarterly); (c) *follow-up lag* — the gap between what was expected and actual payment. “% settled within 7 days of the expense” penalises a functioning monthly cycle and misses late logging. The engine’s metric must pin the anchor event (expense date vs record date) and distinguish *deliberate rhythm* from *slippage*.

**Counter-evidence / limits.** Some groups do log as expenses happen [RE-6af76f77, RS069; RE-301a8cfd, RS069] and settle immediately or within a week [RE-d95bf294, RS045; RE-71f9d7eb, RS041]. Most logging-delay accounts here come from Splitwise reviews and Reddit threads about its free-tier limits, so their salience may be inflated by monetisation complaints.

**Hypotheses.** H2 (logging lag is material), H3 (lateness is judged against the group norm).

---

### KF2. “Not paid yet” is often a timing/liquidity norm, not unwillingness — the app cannot tell the two apart
**Direct evidence.** Several accounts describe payment timed to cash arrival: a Redditor paid for whole trips and “waited till next month for every one to settle (when salary arrives)”; “Some close friends would even disclose upfront that they cash crunch and they would repay on next or next to next month's salary.” [RE-022da486, RS069]. Flatmates settle “every month end or whenever we get our salaries” [RE-850cbdfa, RS072]. Couples describe “kabhi vo dede kabhi main” (sometimes he pays, sometimes I do) and leaving money in a pocket or car [RE-efa7ffba, RS052]. One flatmate group pools around ₹5k each for rent into one person’s account each month [RE-9bda74f4, RS072]. A disciplined group “pay it on the instant or within the stipulated time” partly because “everyone is aware of the struggles they had.” [RE-d95bf294, RS045]

**AI interpretation.** A recorded balance is an *open item*, not an overdue debt. Some households/groups hold balances open deliberately and clear on salary day or by alternating who pays. Any benchmark that counts these as “late” overstates the behavioural problem. Conversely, the brief’s own rule — do not assume delayed payment means unwillingness — is supported directly by these accounts.

**Counter-evidence / limits.** Not all delay is liquidity or rhythm. The same corpus contains avoidance, forgetting, defensiveness and free-riding: see KF3 and [RE-2003955f, RS070; RE-8c60e707, RS070; RE-0139fd63, RS059]. The public data cannot say what share of late balances fall into which bucket.

**Hypotheses.** H4 (cash-flow timing explains a substantial share), H5 (a pre-agreed settlement trigger reduces perceived lateness).

---

### KF3. The social cost of asking is the binding constraint — and the reminders users ask for are the thing the brief forbids
**Direct evidence (awkwardness).** Asking for one’s own money can offend: after weeks of waiting, a PG roommate reacted with “will pay bro i remember your money” and the OP “felt i made a mistake by asking” [RE-31e84c27, RS041]. A frequent payer says “the bill just sits on the table until I eventually pick it up” and he ends up chasing everyone “which I absolutely hate doing”, to the point he avoids going out [RE-429c2385, RS070]. Asking is labelled: “you get labelled as that … Not worth the effort.” [RE-a5ecaf53, RS070]; “i am considered as a miser in this group” [RE-69fd8996, RS045]; “I dont want to look cheap” [RE-9584df9e, RS049]; saying “Splitwise” drew a reaction “like i just said some bad word” [RE-5d321efe, RS042]. A friend told one payer he “created this expectation by stepping up from the beginning.” [RE-a0ccd2d9, RS054]. After a week, some friends “send only then & that too with an offended attitude” and reply “irraa tharen daa” [RE-6f0920b5, RS042].

**Direct evidence (reminders are asked for, and often ignored).** A PhonePe reviewer asks for “a send reminder button to remind the people. It’s very hard to let people know that some amount is pending on them to pay.” and adds “sometimes people ignore the notifications.” [RE-53f2535b, RS002]; another says a PhonePe group’s app “keeps sending notifications to settle the balance” [RE-ba4f7590, RS070]; a Splitwise reviewer notes it “lacks a payment request feature” [RE-53163f15, RS046]; one Redditor suggests sending “a weekly reminder via the app but share it via whatsapp instead.” [RE-65b34bcb, RS042] Yet another reports: “I have tried sending nudges through Spltiwise app and email reminders but no luck.” [RE-9584df9e, RS049] and “When people don't want to pay, they won't settle Splitwise either” [RE-8c60e707, RS070]. A positive norm works without reminders: in 6 years, “i had a single conversation with any of my friends i go out with about money” [RE-712d1217, RS070]; a group enables “simplify debt” so members “never really” pay each other explicitly and only settle leftover balances quarterly [RE-89c47f9c, RS070]

**AI interpretation.** The ask is costly because it converts a shared social occasion into a claim between individuals. Reminders make *sending* easier but do not make *receiving* less offensive; the existing evidence shows nudges and notifications being ignored, though it does not prove new reminders would never work. Under the brief, automated reminders/nudges to people who owe are prohibited anyway. The in-scope opportunity suggested by this evidence is to reduce the need for a personal ask: make the record neutral and visible, make the clearing expectation explicit up front, and make it easy for the payer to understand their own position — **not** to automate pressure on the debtor.

**Counter-evidence / limits.** Reminder demand is genuine and repeated (PhonePe review; RS046; RS049 wanted a way to get paid; RS042’s WhatsApp-sharing workaround). Some groups explicitly normalise chasing: “Chase them shamelessly.” [RE-3f738ea1, RS070] and friends who “insist me to use this app” [RE-e553e6f9, RS042]. A new reminder product might work for some; the corpus cannot settle that, and the brief rules it out regardless.

**Hypotheses.** H5, H10.

---

### KF4. Low-stakes, frequent expenses (meals, outings) are the awkward core; trips have an end-point and settle better
**Direct evidence.** Trip expense-splitting looks comparatively structured and fast: “We create one for every trip. And then settle up at the end of the trip.” [RE-b08c07fc, RS066]; “A boys trip with 6 folks over 4 days was a breeze in settling dues and tracking the same. No more clunky excel sheets and brain gymnastics.” [RE-abb407e9, RS003]; a 20-person trip was “super easy” for the organiser [RE-a6814c1c, RS006]. Records are kept during the trip and cleared at the end [RE-6af76f77, RS069; RE-301a8cfd, RS069; RE-14ed0501, RS069; RE-0c42687b, RS069]. By contrast, the recurring, small-value, face-to-face settings produce the awkwardness narratives: M28 avoiding going out with friends [RE-429c2385, RS070]; always paying ₹500–1,000 at weekend outings [RE-a0ccd2d9, RS054]; the “miser” label with new friends [RE-69fd8996, RS045]; “₹40 auto rides” still logged because the group has a habit [RE-712d1217, RS070].

**AI interpretation.** The harder problem may not be the large trip balance but the small, repeated, ambiguous everyday expense among friends: the amount is small enough that asking feels petty, yet frequent enough that it accumulates. Trips have a natural deadline, a defined participant list, and an explicit closing moment; daily life does not. This suggests the “within 7 days” goal is most strained in recurring social meals/groceries, not one-off trips.

**Counter-evidence / limits.** Trips also fail: one Redditor ended up owed ~₹40k after a trip [RE-7511f73f, RS050]; a 2-day logging backlog [RE-73c140e3, RS055]; and in the non-India context, a $2,600 card bill with two friends unpaid 12 days after return [RE-64ab3c11, RS068 — non-India context only]. Trip balances can be large and disputed; small amounts are sometimes chased for a year (₹500, [RE-0139fd63, RS059]) and sometimes deliberately let go (₹25k written off, [RE-38c352a8, RS059]).

**Hypotheses.** H11 (fair-rule clarity is the most consistent unmet need in shared living), and MVP targeting should test both recurring meals and trips.

---

### KF5. Couples mostly reject the debt-ledger frame; “shared expenses” for them means pooling, ratios, alternating or tracking — not receivables
**Direct evidence.** Strong stigma in Indian relationship threads: “Pati patni bc splitwise kar rahe h. Shaadi kyu kare the ??” [RE-42a291fa, RS048]; “I would actually call off the marriage if my partner puts up expenses on splitwise” [RE-11ab1a8a, RS062]; “Is this your husband or your flatmate?” [RE-0df9add5, RS062]; “Putting all shared expenses on Splitwise makes your whole relationship transactional.” [RE-a38796d2, RS062]. Alternative norms in use: “All the money that comes in is ours, all that goes out is ours. No split.” [RE-be903164, RS053]; income-proportional sharing (“if your income is 65:35, you should split expenses 65:35” [RE-b381c6e2, RS053]); “We only use Splitwise for vacations” [RE-4987ea3e, RS062] with vacations at 50/50 [RE-172fa6a6, RS062]; alternating payment [RE-efa7ffba, RS052]; imputing rent for employer-provided housing [RE-aa6579b6, RS048] and “Marriage not math” [RE-f9f05713, RS048]. A couple describes the mismatch with existing tools: “Sometimes I pay for myself. Sometimes we split. Sometimes one of us just covers the other completely.”; “It feels like overkill for some things and missing the point for others.”; “We've been stuck on a shared Excel sheet for a year and it's embarrassing honestly.” [RE-df94465c, RS056]. One partner describes marking common expenses in Splitwise and clearing “at the end”, which also helps them “track our spend , let us budget” [RE-e11601e6, RS062].

**Counter-evidence.** Some married couples do use Splitwise happily for years [RE-af71bc12, RS056; RE-172fa6a6, RS062], and one married couple built their own private alternative [RE-9941b0c7, RS056]. The stigma quotes are Reddit opinions, not a representative survey; they may also reflect a young, urban, relationship-subreddit audience. In the non-India YouTube sample, comments split between proportional splitting and “we are one team” [RE-6fccccf5, RE-1ee4947c, RS023 — non-India context only].

**AI interpretation.** For couples, a receivables ledger can *create* the relational problem the product is meant to solve. The meaningful job is shared visibility/tracking of household spending and fairness of contributions (including non-cash contributions such as housing), not settling a debt within seven days. Any MVP for couples should avoid debt language entirely.

**Hypotheses (exploratory, not separately numbered).** Test in interviews whether couples would use a no-debt shared tracker versus a split ledger, and whether any debt language triggers the reactions quoted above.

---

### KF6. People check and doubt numbers; trust comes from visibility and an audit trail, and it breaks when records vanish
**Direct evidence (checking).** “I just sit with a pen and the bill and write our initials next to the items so i know who to divide it amongst.” [RE-87b8207a, RS072]. A trip group retains bills and attaches them: “Kisi k Mann mein doubt hone ka chance hi mat do. Keep it clear.” [RE-0c42687b, RS069]. Others keep UPI screenshots and remarks [RE-378a8fce, RS069], audit every trip expense [RE-0c42687b, RS069], or question the algorithm: “Dev might want to check again the computation behind the simplified debt.” [RE-37df56b6, RS006]. A 20-person trip needed “group leaders to manage splitwize” for people who did not understand English labels like “settle up” [RE-a6814c1c, RS006]. One review asks that the payer be able to split with just a name, because “In large groups there is always at least 1 person who not willing to use the app rendered it unusable to others.” [RE-9baddf34, RS006]

**Direct evidence (records vanishing / money moving unexpectedly).** Google Pay reviews in 2026 are dominated by one failure: “Split groups keep disappearing!” and having to “manually search for the group every single time” [RE-104d47f1, RS001]; “What if i missed it? What if i dont remember the name?” [RE-87ed4253, RS001]; “it's easy to miss a pending payment in a group that's past a week. One can be part of so many groups and people tend to settle the splits after few weeks.” [RE-01f856ea, RS004]; “I am straining my brain to search for unpaid payments and unpaid receivables” [RE-d4d4b391, RS004]. PhonePe help-seeking on YouTube: ₹1,000 got diverted into a split (`wo split me chla gya hai`) while the recipient says they don’t know about it [RE-9553a631, RS010]; after splitting, “money account Loki add katledu” (money was not added to the account) [RE-1bcb66cc, RS012]; bank balance showed ₹50 less after receiving ₹50, with a split screenshot [RE-94bf7a2e, RS017]. PhonePe reviewers ask for consent before being added [RE-d32d5814, RS005], and a delete/exit option for splits created by mistake [RE-361dcd44, RS005; RE-49e05bd6, RS009]. On the other side, Splitwise gets credit for being the place where group balances are visible and easy for a 6-person house [RE-71f9d7eb, RS041], “one of the best utility apps” [RE-5765edb4, RS006], where “when it come to money every thing must be clear” [RE-12e9fe8c, RS003].

**AI interpretation.** Trust in a shared-expense record has two conditions: (1) *correctness/auditability* — I can see how the balance was computed and check it against the bill; (2) *persistence and findability* — pending items don’t disappear or get buried. Google Pay’s problem, as voiced by reviewers, is not arithmetic but retrieval: pending splits are invisible unless you remember the group name. PhonePe’s is control and clarity of money routing. Both erode the very “shared record” function that makes tracking useful.

**Hypotheses.** H9 (visible, auditable breakdown increases trust and reduces disputes).

---

### KF7. UPI-native group splitting is widely mentioned but the public evidence on it is thin; payment rails are not the same as settlement discipline
**Direct evidence.** Indian Redditors routinely recommend Google Pay or PhonePe for splitting: “gpay has split option” [RE-8b13ab93, RS041]; “Me and my friends have been using the Google pay split option for so long. It has all the basic features anyone needs.” [RE-c9287196, RS055]; “This really works, when people open gpay they will see this split and pay.” [RE-713ed2e7, RS045]; “GPay is much better honestly.” [RE-09baa0f7, RS045]. One user tested PhonePe and called it “spot on” [RE-3fc6357b, RS046], and another recommends creating a PhonePe group and settling “payment there itself via UPI” [RE-f1301e88, RS046]. One commenter recalls cash pools of ₹3k each on older trips and says his group now uses Splitwise [RE-97866c35, RS066], while a 2025 Mint article says Splitwise remains “the top choice” for young urban roommates, couples and travel buddies despite Google Pay’s group split (reported claim, [RE-b66b2619, RS027]). But the direct public evidence on Google Pay and PhonePe is small: **19 Google Pay** and **5 PhonePe** app reviews passed the screen, plus a handful of Reddit and YouTube mentions.

**AI interpretation.** UPI apps own the actual money movement and have default distribution, so their group split is the natural first attempt for many users. Their public review evidence points to a *visibility/retrieval* failure (pending groups disappear) and *control* issues rather than to settlement norms. We cannot say whether Google Pay or PhonePe users settle faster or slower than Splitwise users: complaints about UPI apps are sparse and recent, and most reviewers of general UPI apps never mention splitting at all.

**Counter-evidence / limits.** Limited volume: 24 app reviews, and 13 YouTube comments that are mostly help/how-to questions (5 on PhonePe split problems, 3 on Splitwise usage, 1 on a Google Pay split group, and 4 on the flagged non-India couples video). Nothing here measures the share of split users who use each app. The 2026 Google Pay review wave may reflect a UI change and complaint-biased feeds, not the overall experience.

**Hypotheses.** Product choice depends on where the evidence and testability are; see §7.

---

### KF8. Public evidence is complaint-skewed and asymmetric across the three products, so it can frame the problem but not rank products or estimate rates
**Direct evidence (of the skew).** Splitwise accounts for 1,900 of 2,229 items by product scope (85.2%); 1,795 are Splitwise app reviews. Of those, 886 (49.4%) are 1★; raw keyword presence is dominated by monetisation terms — `limit` 468 (26.1%), `free` 423 (23.6%), `subscription` 306 (17.0%), `ads` 164 (9.1%) — while `settle` appears in only 142 (7.9%), `remind` in 13 (0.7%), `roommate` in 29 (1.6%) and `upi` in 33 (1.8%). (Keyword presence is not a theme count.) Reviews say things like “allow only 3 expenses per day” [RE-0442d737, RS006], “Can't add any more expenses today with free account.” [RE-34c66e3a, RS006], “unskippable ads between every expense” [RE-02b5d55c, RS006], and “The paid tier is too expensive for me” [RE-92440a95, RS006] — alongside long-tenure positive reviews and switching intent [RE-3c3076a2, RS006; RE-3ac908ac, RS064].

**AI interpretation.** Splitwise evidence is deep on the *social and behavioural* side only because Reddit and Mint discuss it; its own review stream mostly measures monetisation resentment (and, through the `adjacent` screen, logging friction). Google Pay and PhonePe evidence is too thin to characterise their users. Choosing the product is therefore a strategic trade-off (§7), not an evidence-based ranking of the three. Any claim of the form “Indians use/prefer X” is unsupported here.

---

## 4. Part 1 questions — evidence, interpretation, counter-evidence, hypotheses

### 4.1 Why do people add shared expenses, and what do they expect next?

**Direct evidence.**
- To remove the mental arithmetic and the awkward ask, and to keep a neutral written record. An Indian Express explainer (secondary) says splitting “can easily lead to confusion, disagreements, and accounting headaches.” [RE-f12793c9, RS028]. A Mint interviewee reframes the ask: “Clear my Splitwise” instead of “You owe me money” [RE-c8442602, RS027]; another says the app “takes off the burden of accountability of the individual and puts it on the entire group to some extent.” [RE-de75a982, RS027]. On Reddit: “Everyone installs the app, so everyone can see who paid for what.” [RE-5f718f49, RS069].
- To remember and understand spending, not only to divide it: tracking helps “understand where the expenditure was done” [RE-301a8cfd, RS069]; a couple marks common expenses in Splitwise, which “also helps us track our spend , let us budget” [RE-e11601e6, RS062].
- What is actually used (self-reported by a competing-app founder, so treat as a claim): equal split, settle-up button and group balance view mattered; receipt scanning, multi-currency, complex rules and recurring expenses were touched by “<3% of users” [RE-959f0b3b, RS055].
- Flatmates add grocery/bill expenses under an agreed rule: common items shared, personal items separate [RE-9bda74f4, RS072]; fixed bills shared by confirmed roommates even if someone travels, usage bills relaxed [RE-9bda74f4, RS072]; initials on the bill decide who shares what [RE-87b8207a, RS072].
- Trips: people want per-expense participant tracking, especially when two or more people split off from the group [RE-436321c6, RS069]; registration of personal spending that nobody owes for [RE-88ef63d9, RS011]; and collection of contributions before an outing, which expense-only apps don’t handle [RE-3d858d22, RS011; RE-4cfa136c, RS002].
- What they expect next: a correct net position and a clear clearing moment. Positively described: Splitwise “tells you how much you owe to each and every person” for a 6-person house [RE-71f9d7eb, RS041]; “please pay u and put it on splitwize” [RE-a6814c1c, RS006].

**AI interpretation.** The job-to-be-done at the moment of adding is *“make sure this is remembered fairly, without me having to bring it up later.”* People expect the record to be shared/visible, the split to match the rule they consider fair, and the balance to be available at the point of clearing. Analytics and advanced splitting rules are not what users describe wanting next; certainty about who owes what and when it gets cleared is.

**Counter-evidence / contradictions.** Some groups deliberately avoid apps: taking turns paying [RE-1d1d4646, RS066], a cash pool [RE-97866c35, RS066], Excel [RE-14ed0501, RS069], or custom software [RE-9941b0c7, RS056]. Adoption is often pushed by one or two members (“My friends LITERALLY insist me to use this app” [RE-e553e6f9, RS042]); a member unwilling to install can render an app “unusable to others” [RE-9baddf34, RS006]. Mint’s viral Excel tweet — “the CA in our group sent this (Excel) sheet with the split” [RE-11ca50ba, RS027] — is a reminder that the spreadsheet is the fallback people joke about, not evidence of what most people do.

**Hypotheses.** H1.

---

### 4.2 What happens between adding an expense and settling it?

**Direct evidence.**
- **Most groups use a cycle, not immediacy.** Weekly: six people sharing three rooms split a week’s spending at week end, with Splitwise — you “can even pay thru gpay from that app directly” [RE-71f9d7eb, RS041]. Monthly: “monthly once settle pannuvom” [RE-e553e6f9, RS042]; “Usually Splitwise balances are settled up every month end or whenever we get our salaries” [RE-850cbdfa, RS072]. End of trip: [RE-b08c07fc, RS066; RE-6af76f77, RS069]. Quarterly leftover: “We have simplify debt enabled, so we never really … each other explicitly… Maybe once in a quarter, we settle the leftover balances.” [RE-89c47f9c, RS070].
- **Clearing waits for a trigger.** A new trip forces an old settlement: “we are planning a trip together next month, and need to start a new chapter for trip expenses.” [RE-7511f73f, RS050]. Credit-card timing: expenses go on cards and are “mostly settled before credit card bills are generated” [RE-14ed0501, RS069]; another describes swipe in week 1, bill in week 3, “and by then nobody remembers who owes what.” [RE-df94465c, RS056]. Salaries: [RE-022da486, RS069].
- **Logging itself lags.** “it took us 2 days after the trip to just add everything” [RE-73c140e3, RS055]; “became too lazy to actually calculate and add to splitwise” [RE-7511f73f, RS050]; small UPI payments “are easy to forget by the time everyone gets home” [RE-436321c6, RS069]; tracking happens during the trip or at day end [RE-301a8cfd, RS069] and group cash/UPI expenses get logged later [RE-0c42687b, RS069].
- **Clearing frequently happens without an app payment.** Simplify-debt adjustments as “someone else picks the tab next time” [RE-89c47f9c, RS070]; “whoever is most negative pays the next bill” [RE-2566f0d2, RS069]; cycling payments among friends [RE-e553e6f9, RS042]; rent adjustment [RE-81cf06d9, RS041]; UPI screenshot plus remarks shared in the group then total divided at the end [RE-378a8fce, RS069].
- **The record is a precondition, not the finish line.** “At least there's a written record of the money owed. It's not a guarantee tool. But at least it's a nudging tool.” [RE-2d57f8ba, RS070]; “Chase them shamelessly.” [RE-3f738ea1, RS070].

**AI interpretation.** The “between” state is a *queue with a group-specific clearing rule*. It ends when (a) the group’s clearing trigger occurs and (b) someone nets, pays or adjusts. In cooperative groups with a shared record, netting can happen with no payment at all. Delay arises when the queue has no trigger, when logging is backlogged, or when the person owed must chase. This is why adding a reminder to an app that is not the settlement rail (Splitwise) may do little, while an app that *is* the payment rail (UPI apps) still has to keep the pending item visible.

**Counter-evidence / contradictions.** Some groups clear instantly or within a stated time [RE-d95bf294, RS045]; some users report never discussing money because everyone eventually pays via Splitwise [RE-712d1217, RS070]. In the non-India context, one 12-person trip settled every balance within an hour of the final receipt [RE-f0d2a70c, RS068 — non-India context only]. *Within 7 days* is not the universal target; for monthly-salary groups it is not even the intended cycle.

**Hypotheses.** H2, H3, H6.

---

### 4.3 Why do some people settle in days and others in months?

**Direct evidence — faster cases.**
- **A norm and a habit already exist.** In one group, “we all transitioned from a stage of depending on savings to having their own source of income” and “everyone is aware of the struggles they had”; they pay “on the instant or within the stipulated time” [RE-d95bf294, RS045]; “It's less awkward when it becomes a habit to track all group expenses in splitwise.” [RE-eaadd636, RS045]; “clear your dues periodically. Avoids awkward conversations like this.” [RE-2945fd36, RS041]; advice: “make sure you settle up within a week. Anything more, and they forget all the fun they had and only remember you asking them money.” [RE-dfcf8992, RS049].
- **A clear end-point.** End-of-trip settlement with a defined group [RE-b08c07fc, RS066; RE-abb407e9, RS003]; weekly settlement in a shared house [RE-71f9d7eb, RS041]; the non-India context of 12 solo travellers paying “within an hour of the final receipt being entered.” [RE-f0d2a70c, RS068 — non-India context only]
- **Closeness and daily contact.** “With friends it has been easier for me. There was an understanding.” [RE-850cbdfa, RS072]; app works with “a roomate where you see the person daily,” not with friends you meet occasionally [RE-c444f791, RS070].
- **A tool that is already open.** Google Pay split “really works, when people open gpay they will see this split and pay.” [RE-713ed2e7, RS045]

**Direct evidence — slower cases.**
- **Stated liquidity timing.** Paid for whole trips, settled “when salary arrives”; friends disclosed a cash crunch and repaid “on next or next to next month's salary.” [RE-022da486, RS069]. This must not be read as unwillingness.
- **Avoidance of facing the balance.** “We had been pushing it off for months because we both didn’t want to face who owed whom” [RE-7511f73f, RS050].
- **The ask is avoided or resented.** Bill sits until the payer picks it up; he hates chasing [RE-429c2385, RS070]. After a week, no money; “some get annoyed” [RE-6f0920b5, RS042]. Being asked offends the roommate [RE-31e84c27, RS041]. People “mock you in group and don't actually return money” [RE-4002f129, RS066].
- **Even formal nudges fail for some.** Nudges + email reminders, “no luck”; a few unpaid >1 year [RE-9584df9e, RS049]. “When people don't want to pay, they won't settle Splitwise either” [RE-8c60e707, RS070]. Free-riders leave the debt rising “as a number in Splitwise” [RE-2003955f, RS070].
- **Record doesn’t exist or is not trusted.** Months of pushing off because rent was never on Splitwise and they became lazy to add [RE-7511f73f, RS050]; pending UPI split groups buried after a week [RE-01f856ea, RS004].
- **Relationship distance and low trust.** Caution with strangers [RE-850cbdfa, RS072]; no daily contact with random friends [RE-c444f791, RS070].
- **Small recurring amounts feel awkward to raise.** ₹500 owed for over a year, repeated promises “2-3 din mein bhej dunga”, then ignored across apps [RE-0139fd63, RS059]; someone else wrote off ₹25k after constant calls [RE-38c352a8, RS059]; advice: lend only what you can forget [RE-7ac03bb5, RS059].

**AI interpretation.** Two families of reasons recur: **timing** (money arrives with salary, or at a natural closing point) and **avoidance** (asking or being asked is costly; people push the topic away; a few exploit it). The first is non-problematic from a fairness standpoint; the second is the real problem the brief targets. The data cannot tell us their relative share. A plausible reading is that the fastest groups are those with a shared, taken-for-granted clearing rule and frequent contact; where there is no rule, the payer’s chase becomes the only mechanism, and that chase is socially expensive and unreliable.

**Counter-evidence / limits.** Some accounts frame non-payers as shameless or indifferent rather than liquidity-constrained [RE-2003955f, RS070; RE-2d57f8ba, RS070; RE-4002f129, RS066]. The corpus cannot adjudicate motives. The non-India thread [RE-64ab3c11 and RE-f0d2a70c, RS068] is excluded from India claims.

**Hypotheses.** H3, H4, H5.

---

### 4.4 How do people settle in practice (app / UPI / cash) and what happens afterwards?

**Direct evidence — instruments actually described.**
- **UPI apps / direct UPI.** Google Pay group split: [RE-c9287196, RS055; RE-8b13ab93, RS041; RE-713ed2e7, RS045; RE-09baa0f7, RS045; RE-5dac2fee, RS042; RE-e8c6c069, RS054]. PhonePe group + UPI settlement: [RE-f1301e88, RS046; RE-3fc6357b, RS046]. Direct UPI screenshots with remarks: [RE-378a8fce, RS069]. Splitwise + manual UPI is implied by “can even pay thru gpay from that app directly” [RE-71f9d7eb, RS041] and a request for a payment option inside settle-up [RE-2c47a4aa, RS003]. *No data on how many settlements use each route.*
- **Cash, pooling and kitty.** Old-style trip pool of ₹3k each in cash [RE-97866c35, RS066]; in the newer practice, each person sends ₹2,000 to one person and the leftover is split and refunded [RE-bc2bfea2, RS061]; four flatmates each put about ₹5k into one account for rent [RE-9bda74f4, RS072]; cash left “in his car or pocket” [RE-efa7ffba, RS052].
- **Netting / turn-taking / cycles without explicit payment.** Simplify-debt + quarterly leftover [RE-89c47f9c, RS070]; most-negative pays next bill [RE-2566f0d2, RS069]; take turns paying when friends dislike splitting [RE-1d1d4646, RS066]; monthly settling but “we cycle payments among ourselves so balance avvlo varaadhu” [RE-e553e6f9, RS042].
- **Offsets and non-cash adjustments.** Deduct from rent share [RE-81cf06d9, RS041]; rent offset against deposit [RE-7511f73f, RS050]; breakage added to Splitwise [RE-b154817e, RS047]; new flatmate buys out shared appliances minus 5% depreciation [RE-b4c52bc7, RS047; RE-89449a7d, RS047]; rent appliances instead of owning [RE-b60e6717, RS047].
- **Non-app records.** Numbers/Excel [RE-14ed0501, RS069; RE-df94465c, RS056], pen-and-bill initials [RE-87b8207a, RS072], custom tool [RE-9941b0c7, RS056].

**Direct evidence — what happens afterwards.**
- **Group norms absorb it.** “we abuse each other and chat regarding that in group chat and move on.” [RE-850cbdfa, RS072]; reminders and banter in a WhatsApp group [RE-b365db60, RS049]; weekly reminder shared via WhatsApp [RE-65b34bcb, RS042].
- **Records are reused for budgeting.** [RE-e11601e6, RS062; RE-b381c6e2, RS053].
- **Relationship costs when it fails.** Stop paying first [RE-7ee9491b, RS041]; stop going out [RE-429c2385, RS070]; write off debt [RE-38c352a8, RS059]; block the person [RE-0139fd63, RS059]; treat the app as a filter for friends [RE-2d57f8ba, RS070]; a “messy conversation” when selling to ex-roommates [RE-a01a9041, RS047].
- **Silent settlements are not observable here.** People rarely post “nothing happened”; see §5.

**AI interpretation.** The settlement instrument is often separate from the tracking instrument, and many “settlements” are not payments at all but netting events, offsets or turns. Afterwards, the ledger returns to the background or becomes a symbol of trust/betrayal. For measurement, “settled” should mean *the balance between people is cleared or expressly adjusted* — not “a payment was made” — and should be tracked from the group’s own clearing norm.

**Counter-evidence / limits.** All practice descriptions are self-reported; no payment records were collected (and none should be). Cash/UPI splitting is under-described because the corpus has few non-app posts from older or non-metro users.

**Hypotheses.** H6.

---

### 4.5 Who pays first and who settles last — and what is our own role in the evidence?

**Direct evidence.**
- **The narrators are overwhelmingly the payers / trackers / chasers.** “I always end up being the one who pays the bill. It’s usually between 500-1000.” [RE-a0ccd2d9, RS054]; “most of the time it's me paying it” [RE-6f0920b5, RS042]; “I am the person in my group who tracks expenses during the trip” [RE-301a8cfd, RS069]; “I'm usually the person who goes through the bill and adds it to splitwise.” [RE-87b8207a, RS072]; the friend who tracked UPI/cash and later logged [RE-0c42687b, RS069]; trip payer with $2,600 on card [RE-64ab3c11, RS068 — non-India context only]; “I have a huge friend circle… I am a kind of person who generally gets forward to pay for the group” [RE-9584df9e, RS049].
- **Roles can be shared or assigned.** Friends upload on a non-user’s behalf [RE-e553e6f9, RS042]; “everyone installs the app, so everyone can see who paid for what” [RE-5f718f49, RS069]; one friend automatically asks for the split even when another goes to pay [RE-33f2ad4e, RS054]; in a 20-person trip, “group leaders” manage the app for others [RE-a6814c1c, RS006]; a friend tells the payer he “created this expectation by stepping up from the beginning.” [RE-a0ccd2d9, RS054].
- **The person who always falls behind is described, not heard.** Friends who act busy when the bill comes [RE-6f0920b5, RS042]; people who don’t pay despite Splitwise [RE-2d57f8ba, RS070]; the borrower who kept saying “2-3 din mein bhej dunga” [RE-0139fd63, RS059].

**AI interpretation.** There is a strong **self-selection/role bias**: the people who post are the ones carrying the cost and the emotional labour of chasing. We cannot estimate who typically pays first or settles last, nor what fraction of group members are chronic late payers. The “always pays first” role appears to be sticky once established (the “created this expectation” comment), and is sometimes resented. For the brief’s target segment, the natural *user* of a tool may be the recurring payer/tracker — but the *beneficiary* is the whole group, and the MVP test must include late settlers and quiet members, not just fellow payers.

**Counter-evidence / limits.** Counter-examples of non-payers being generous (school friends split unevenly “based on who has more money” [RE-69fd8996, RS045]), or of a friend covering the other in couples [RE-efa7ffba, RS052], show that “who pays” is not a fixed personality trait. The corpus contains no first-person account from someone who admits to habitually delaying payment.

**Hypotheses.** H7, H8.

---

### 4.6 What do people check, trust or doubt in balances?

**Direct evidence.**
- **Manual verification against the source.** Pen + bill with initials per item [RE-87b8207a, RS072]; retain and attach bills [RE-0c42687b, RS069]; UPI screenshots and remarks in WhatsApp [RE-378a8fce, RS069]; check the Numbers/Excel file and split at the end [RE-14ed0501, RS069]. “Kisi k Mann mein doubt hone ka chance hi mat do. Keep it clear.” [RE-0c42687b, RS069]
- **Doubt about the algorithm or app.** Simplified-debt computation questioned with a worked example [RE-37df56b6, RS006]. In one shared-house settlement, manual calculations revealed mistakes (“bro had miscalculated the utilities, which I corrected”) and the amount owed flipped back and forth every few minutes [RE-7511f73f, RS050].
- **Doubt/distrust due to invisibility or misrouted money.** Google Pay pending split groups vanish or must be searched by remembered name; unpaid amounts get buried after a week [RE-104d47f1, RS001; RE-87ed4253, RS001; RE-01f856ea, RS004; RE-3f4150d8, RS004; RE-d4d4b391, RS004]; a list of all groups would help [RE-9cbb1fa2, RS001]. PhonePe: ₹1,000 unexpectedly went to a split [RE-9553a631, RS010]; money not showing in account after a split [RE-1bcb66cc, RS012]; balance ₹50 less after receiving ₹50 [RE-94bf7a2e, RS017]; consent before being added [RE-d32d5814, RS005]; delete/exit a split created by mistake [RE-361dcd44, RS005; RE-49e05bd6, RS009; RE-0d6f29f6, RS026].
- **Difficulty reading the balance.** 20-person trip needed leaders and English expressions like “settle up” confused members [RE-a6814c1c, RS006]; adding people requires email/phone (wanted split-by-name for personal tracking) [RE-9baddf34, RS006; RE-d2e0d555, RS006].
- **Trust when it works.** 6-person house: it “tells you how much you owe to each and every person” … “it is very easy.” [RE-71f9d7eb, RS041]; “one of the best utility apps” [RE-5765edb4, RS006]; “when it come to money every thing must be clear” [RE-12e9fe8c, RS003].

**AI interpretation.** “Trust” here is less about complex math than about *being able to see and reconstruct* the balance, and *being able to find it when it is due*. The audit trail is often manual and social (bill + initials + screenshots + group chat), which suggests an in-app breakdown/audit view that mirrors how people already verify could be valued. Disappearing pending items in UPI apps break the memory function at the exact moment it matters.

**Counter-evidence / limits.** Many positive reviews and posts never mention verification; they simply say the app is easy. The GPay/PhonePe complaints are recent/unrepresentative. No data on whether trust issues actually delay settlement (plausible but untested).

**Hypotheses.** H9.

---

### 4.7 What do people say outside the app about money owed?

**Direct evidence.**
- **Group chat is the real settlement channel and the arena for norms.** WhatsApp: UPI screenshots + remarks [RE-378a8fce, RS069]; “guys please clear up the splitwise debts, need the money!” [RE-b365db60, RS049]; a weekly app reminder shared via WhatsApp [RE-65b34bcb, RS042]; group chat banter after clearing [RE-850cbdfa, RS072]; “messy conversation” over selling shared things to ex-roommates [RE-a01a9041, RS047].
- **Direct asks get defensiveness, delay, social punishment.** “will pay bro i remember your money” [RE-31e84c27, RS041]; after a week no money, offended attitude and “irraa tharen daa” [RE-6f0920b5, RS042]; being mocked in front of the group for asking, and money still not returned [RE-4002f129, RS066]; repeated “2-3 din mein bhej dunga” for 7–8 months, then ignored on Instagram/WhatsApp/Telegram/calls [RE-0139fd63, RS059].
- **Labels and stigma.** “chindhi … jo chhoti chhoti cheezo ka hisaab rakhta hai” [RE-a5ecaf53, RS070]; “miser” [RE-69fd8996, RS045]; “look cheap” [RE-9584df9e, RS049]; “Splitwise” as a bad word [RE-5d321efe, RS042]; couples’ stigma (see KF5) [RE-42a291fa, RS048; RE-11ab1a8a, RS062; RE-0df9add5, RS062; RE-a38796d2, RS062].
- **Positive normalisation.** “Clear my Splitwise” as an easy ask [RE-c8442602, RS027]; “Chase them shamelessly.” [RE-3f738ea1, RS070]; “please pay u and put it on splitwize” [RE-a6814c1c, RS006]; one user hates Splitwise but says “my colleague refuses to try alternatives” [RE-11534bc9, RS055]; it is “literally a verb in some friend groups” (competing founder’s observation) [RE-959f0b3b, RS055].
- **Code-mixed language is the register.** “chalo contri kardo ab sab”, “chindhi”, “hisaab”, “ghar pe nahi hai”, “settle pannuvom”, “irraa tharen daa”, “Gpay la ye split pannikalam” [RE-33f2ad4e, RE-a5ecaf53, RE-5d321efe, RE-0139fd63, RE-e553e6f9, RE-6f0920b5, RE-5dac2fee].

**AI interpretation.** The ledger does not remove money talk; it relocates it. Group chat is where the meaning of a balance is negotiated — as banter, as a request, as an insult, or as a label. A group-visible record can be experienced as neutral (“the app says it”) or as public shaming (“he added me and the app is demanding money”). Which one depends on framing, prior norms, and who controls visibility. Under the brief we cannot “send” anything to the group from the MVP, so the product’s language and who-sees-what matter.

**Counter-evidence / limits.** Reddit over-represents conflict stories and under-represents routine friendly repayment. The positive quotes show that for many groups the same words are playful, not hostile. Silence from people who feel no awkwardness at all is expected and unmeasurable here.

**Hypotheses.** H10.

---

### 4.8 Differences by group type, size and amounts

| Group type | What “shared” means (direct evidence) | Usual clearing rhythm | What is hard | Evidence IDs |
|---|---|---|---|---|
| **Flatmates / hostel / PG roommates** | Rent, utilities, common groceries, household items; common vs personal [RE-9bda74f4, RS072; RE-87b8207a, RS072]; fixed bills split among confirmed roommates even if someone travels, usage bills relaxed [RE-9bda74f4, RS072]; large appliances with buy-outs/depreciation [RE-09aa8340, RS047; RE-89449a7d, RS047; RE-b4c52bc7, RS047] | Month-end / salary day [RE-850cbdfa, RS072]; weekly [RE-71f9d7eb, RS041] | Unequal usage (e.g., guest running AC) [RE-702dbb3a, RS067]; entry caps make multi-item logging painful [RE-d2b19234, RS050]; guest/extra-person costs [RE-9bda74f4, RS072]; messy exits [RE-a01a9041, RS047] | Strongest recurring-living evidence, mostly one or two threads (RS072, RS047, RS041, RS050) |
| **Friends / meals / outings** | Equal split, uneven split by who has money, one pays then collects [RE-69fd8996, RS045]; small amounts (₹500–1,000) [RE-a0ccd2d9, RS054]; ₹40 auto rides [RE-712d1217, RS070] | Monthly once + cycling [RE-e553e6f9, RS042]; take turns [RE-1d1d4646, RS066]; simplify-debt adjust next time [RE-89c47f9c, RS070]; some settle within a week [RE-dfcf8992, RS049] | Awkwardness, labels, bill sitting on the table, avoiding outings altogether [RE-429c2385, RS070; RE-a5ecaf53, RS070; RE-69fd8996, RS045]; offence at being asked [RE-31e84c27, RS041; RE-6f0920b5, RS042] | Rich qualitative; conflict-skewed |
| **Trips / travel** | Per-expense participant tracking, including subgroups splitting off [RE-436321c6, RS069]; receipts retained and attached [RE-0c42687b, RS069]; cash pool or one-person pool [RE-97866c35, RS066; RE-bc2bfea2, RS061]; multi-currency (paid feature) [RE-5c42b0f7, RS043] | End of trip [RE-b08c07fc, RS066; RE-6af76f77, RS069]; during-trip logging [RE-301a8cfd, RS069] | Logging backlog at trip end [RE-73c140e3, RS055]; big balances carried after trips [RE-7511f73f, RS050]; app literacy in 20-person groups [RE-a6814c1c, RS006]; personal expenses with no debtor need a place [RE-88ef63d9, RS011]; pre-trip contributions don’t fit expense-only apps [RE-3d858d22, RS011] | Positive and negative trip accounts coexist |
| **Couples / married** | Pooled money [RE-be903164, RS053], income ratio [RE-b381c6e2, RS053], alternate paying [RE-efa7ffba, RS052], rent imputation [RE-aa6579b6, RS048], shared tracker for common expenses [RE-e11601e6, RS062], or Splitwise only for vacations / 50-50 trips [RE-4987ea3e, RS062; RE-172fa6a6, RS062] | Monthly clearing for tracked common expenses [RE-e11601e6, RS062]; otherwise ad hoc | Debt framing rejected as transactional/ridiculing [RE-42a291fa, RS048; RE-11ab1a8a, RS062; RE-0df9add5, RS062; RE-a38796d2, RS062]; tools assume all-shared or all-separate; credit-card timing mismatch [RE-df94465c, RS056] | Moderate, skewed by relationship-subreddit norms; counter-example of married Splitwise users [RE-af71bc12, RS056] |
| **Office / colleagues / family** | Office team outing tracked in a Google Pay group split [RE-8bb6feda, RS004]; family day-to-day expenses in Splitwise [RE-d2e0d555, RS006]; colleagues included in trip/social expense groups [RE-4002f129, RS066; RE-959f0b3b, RS055] | Not enough evidence | Not enough evidence | **Thin** — 2 direct product mentions; no dedicated office/family threads |

**Size and amounts (anecdotal only).**
- Groups of 6 in a house [RE-71f9d7eb, RS041]; 12 on a trip (non-India context [RE-f0d2a70c, RS068]); 20 on a trip with group leaders [RE-a6814c1c, RS006]; “large groups” where one person won’t install the app [RE-9baddf34, RS006]; “huge friend circle” [RE-9584df9e, RS049].
- Observed amounts in quotes: ₹40 auto rides [RE-712d1217, RS070]; ₹500–1,000 meals [RE-a0ccd2d9, RS054]; ₹500 over a year [RE-0139fd63, RS059]; about ₹5k monthly rent contribution [RE-9bda74f4, RS072]; ₹2,000 per person pool [RE-bc2bfea2, RS061]; ₹9,700 then ~₹40k settlement swings [RE-7511f73f, RS050]; ₹25k written off [RE-38c352a8, RS059]; $2,600 card bill [RE-64ab3c11, RS068 — non-India context only].
- **No monotonic amount effect is shown.** Small sums are both pursued for months (₹500) and written off (₹25k); large trip sums can settle fast (boys’ trip [RE-abb407e9, RS003]) or linger. One speaker says “couple of thousand aint cheap” [RE-9cee00c8, RS049], while another calls ₹500 not worth the stress [RE-7ac03bb5, RS059] — illustrating that the *social* value of the money differs by person, not that there is a threshold.

**AI interpretation.** Group type changes the *rule to be agreed* and the *trigger for clearing* more than it changes the core need (fairness + record + low-cost clearing). Flatmates and trips need explicit allocation rules (common vs personal, participant lists, leavers, pools); friends need a low-cost way to handle small, frequent, ambiguous expenses; couples need a non-debt framing altogether. Size amplifies coordination cost and makes one unwilling member a bottleneck. Evidence on office, family, and larger groups is too thin to generalise.

**Hypotheses.** H11.

---

### 4.9 Consistent unmet needs (ranked by breadth of qualitative support)

| # | Unmet need | What people say / do (direct evidence) | Breadth in corpus | Brief constraint fit |
|---|---|---|---|---|
| 1 | **Fair, explicit sharing rules** — common vs personal, fixed vs usage, guests, late joiners/leavers, subgroups, big items, pools/advances | [RE-9bda74f4, RS072; RE-87b8207a, RS072; RE-702dbb3a, RS067; RE-09aa8340, RS047; RE-89449a7d, RS047; RE-b4c52bc7, RS047; RE-436321c6, RS069; RE-88ef63d9, RS011; RE-3d858d22, RS011; RE-4cfa136c, RS002] | Repeated across flatmates, trips, technology threads | **In scope** — clarity/decision support, no payment change |
| 2 | **Visibility and findability of pending balances** | GPay groups vanish / hidden pending splits after a week [RE-104d47f1, RS001; RE-87ed4253, RS001; RE-01f856ea, RS004; RE-3f4150d8, RS004; RE-d4d4b391, RS004; RE-9cbb1fa2, RS001]; “everyone can see who paid for what” [RE-5f718f49, RS069] | Concentrated in 2026 GPay reviews; supported by the general value of a shared record | **In scope** for a tracking/visibility layer; out of scope if it means changing GPay |
| 3 | **A trustworthy, auditable balance** | Pen + bill initials [RE-87b8207a, RS072]; bills attached, expense “audited” [RE-0c42687b, RS069]; simplified-debt doubt [RE-37df56b6, RS006]; new flatmate buy-out transparency [RE-b4c52bc7, RS047]; consent before adding / exit split [RE-d32d5814, RS005; RE-361dcd44, RS005; RE-49e05bd6, RS009] | Recurring across reviews, Reddit | **In scope** (explain, verify, show formula) |
| 4 | **A way to clear without a personal, awkward ask** | Chasing dread [RE-429c2385, RS070]; offence [RE-31e84c27, RS041]; “chindhi”/“miser” labels [RE-a5ecaf53, RS070; RE-69fd8996, RS045]; “Clear my Splitwise” reframing [RE-c8442602, RS027]; remove individual burden [RE-de75a982, RS027] | Core recurring theme across friends, flatmates, couples | **Partly in scope** — cannot send reminders/nudges to debtors; can make payer-side framing, expectations and records clearer |
| 5 | **Unlimited, low-friction logging** | Daily entry cap, ads, Pro price [RE-0442d737, RS006; RE-34c66e3a, RS006; RE-02b5d55c, RS006; RE-92440a95, RS006; RE-b5ac1a9b, RS006; RE-3c3076a2, RS006; RE-5c42b0f7, RS043; RE-3ac908ac, RS064]; import/export and cross-platform [RE-5c42b0f7, RS043; RE-196da908, RS043]; 2-day trip backlog [RE-73c140e3, RS055]; being “too lazy to actually calculate and add to splitwise” [RE-7511f73f, RS050] | Dominant in Splitwise app reviews; secondary in Reddit | **In scope** (logging friction is actionable) |
| 6 | **Explicit reminder / request buttons and UPI-in-app settlement** | [RE-53f2535b, RS002; RE-ba4f7590, RS070; RE-53163f15, RS046; RE-65b34bcb, RS042; RE-2c47a4aa, RS003; RE-f1301e88, RS046] | Genuine but scattered demand | **Out of scope by brief** — see §6 |
| 7 | **Couple/household tracking that is not a debt** | [RE-df94465c, RS056; RE-e11601e6, RS062; RE-be903164, RS053; RE-b381c6e2, RS053; RE-4987ea3e, RS062] | One strong thread + several comments | In scope conceptually; broader than *settling within 7 days* |
| 8 | **Plain language and access** | “settle up” not understood [RE-a6814c1c, RS006]; add by name only [RE-9baddf34, RS006; RE-d2e0d555, RS006]; Hinglish usage [RE-33f2ad4e, RS054] | Sparse but specific | **In scope** (prompt/copy/design) |

**AI interpretation.** Needs 1, 3 and 4 are what people describe *before* they ask for features; needs 5 and 6 are what they ask for *because* of a specific app’s monetisation or missing button. Under the brief, the defensible territory is: reduce ambiguity about what is shared and how it will be cleared, keep the balance and history visible and verifiable, and reduce the personal cost of the ask *without* sending anything to anyone. Whether that actually lifts 7-day settlement is exactly what the MVP test must show.

**Counter-evidence / limits.** The ranking reflects how often themes recur in a purposeful sample, not frequency in the population. App-review complaints about Splitwise limits are numerous partly because the feed is recent and complaint-skewed.

---

## 5. What the evidence does NOT support

- **No settlement rate or share.** Nothing here estimates what percentage of shared expenses in India are settled within 7 days (or 30, or ever), nor the share of fast vs slow groups. The only “rates” in the corpus are Mint’s Similarweb traffic figure (India = 13.71% of Splitwise website traffic, Dec 2024–Feb 2025, second to the US [RE-1559244b, RS027]), Splitwise’s “over 10 million Android downloads globally” [RE-dfd87307, RS027], and competitor-blog claims such as “25–40 shared expenses” for a Goa trip [RE-1e2288ca, RS030] or “More than 18 billion UPI transactions” a month [RE-c95d8d25, RS036] — all reported/claimed figures, none measured or verified by this study.
- **No product ranking or usage share.** Reddit mentions of Splitwise, Google Pay or PhonePe do not show what people use, and the evidence volumes (1,795 vs 19 vs 5 app reviews) are an artefact of our collection and of Splitwise’s brand salience in these communities. Mint’s “top choice” sentence [RE-b66b2619, RS027] is a journalistic claim, not a survey finding.
- **No proof that reminders work or don’t work.** The evidence shows current nudges/notifications are sometimes ignored [RE-9584df9e, RS049; RE-53f2535b, RS002; RE-8c60e707, RS070] and that users request reminders. It does not show whether a better-timed or better-designed reminder would improve settlement; and the brief forbids automated reminders/nudges anyway.
- **No claim that late payment = unwillingness.** The opposite is documented (salary timing, disclosed cash crunch, alternating payment). Chronic free-riding exists as a described behaviour, but prevalence is unknown.
- **No causal directions.** E.g., we cannot say Splitwise reduces awkwardness (people who use it may already have easier groups), that entry limits delay settlement, or that UPI splits make groups faster. These are plausible hypotheses only.
- **No measure of silent settlements or non-posting behaviour.** The corpus only contains people who chose to post. Groups where nothing goes wrong never appear. Reddit comments are partial captures (31 threads, often 40–50% of displayed comments; see `RESEARCH_DATA.md`).
- **No India-specific claim from RS068 or RS023** (US-dollar/U.S. threads) — marked wherever used. And no claim at all from the Mint boilerplate row [RE-66508c41] or from unsourced competitor marketing copy.
- **No generalisation from “we” statements inside quotes.** One group says it will “never really” pay each other explicitly and just adjusts the tab [RE-89c47f9c, RS070]; that is one group’s practice, not a norm.

---

## 6. The constraint tension: what users ask for vs what the brief allows

The brief rules out: automated reminders/nudges to people who owe; monetary incentives, rewards or gamification; changes to payments/UPI. The MVP must not move money, hold payment credentials, or contact anyone in a group. Several observed user requests point straight at the forbidden zone. This table is the bridge from evidence to an in-scope solution:

| What users say they want (evidence) | Why it is out of scope | What is in scope instead (to test) |
|---|---|---|
| A “send reminder button”; app keeps sending notifications; “lacks a payment request feature” [RE-53f2535b, RS002; RE-ba4f7590, RS070; RE-53163f15, RS046; RE-65b34bcb, RS042] | Automated reminders/nudges to people who owe are banned; MVP must not contact anyone in a group | Make the *payer’s own* record and explanation clearer (who owes what, since when, under what agreed rule); help the group set an explicit clearing expectation when the expense is recorded; keep the payer’s view self-serve. Do not send, schedule or draft messages to group members from the MVP. |
| Pay inside settle-up; PhonePe/GPay UPI settlement [RE-2c47a4aa, RS003; RE-f1301e88, RS046] | Payments/UPI must not be changed; no payment credentials | Stop at explaining what is owed and why; state explicitly that payment happens outside the product. |
| Scare tactics, scores, public rankings or rewards to make people pay | Incentives/rewards/gamification banned | Neutral, non-judgmental language and persistent visibility of pending items; fairness explanations, not shame. |
| Pending split groups listed in one place [RE-104d47f1, RS001; RE-01f856ea, RS004; RE-3f4150d8, RS004; RE-d4d4b391, RS004] | In scope only if we build our own tracker; we cannot change Google Pay/PhonePe UI | A prototype that ingests messy group-expense text/spreadsheet (permitted upload feature of the engine) and produces a clean, auditable pending-balances view for the user, with a plain-language explanation. |
| Log advances/pools and split only the excess; track personal items; handle late joiners/leavers [RE-4cfa136c, RS002; RE-88ef63d9, RS011; RE-3d858d22, RS011; RE-436321c6, RS069] | Not prohibited — it’s clarity, not payment | AI structure extraction from ambiguous notes: pool/advance, participants per item, personal items excluded, unequally shared items; transparent assumptions flagged as questions, not silently guessed. |
| Couple mode without debt framing [RE-df94465c, RS056; RE-e11601e6, RS062] | Not prohibited in a tracking tool | Could be an adjacent use case, but outside the narrow 7-day metric; keep as future scope unless the target segment includes couples. |

**AI interpretation.** The brief’s constraints push the solution away from “make people pay” and toward **“make the obligation clear, fair, agreed and visible on the payer’s side, so that the ask — if any — is about a shared rule rather than a personal favour.”** That is testable with a non-reminding, non-paying prototype, and it aligns with the strongest evidence themes: ambiguity of rules, trust in the balance, and awkwardness of the ask.

---

## 7. Product lens: Splitwise vs Google Pay vs PhonePe (for the user’s decision)

The product choice has **not** been made. The table summarises what the public evidence looks like for each and what choosing it would mean.

| | **Splitwise** | **Google Pay** | **PhonePe** |
|---|---|---|---|
| **Public evidence in corpus** | 1,900 items mention it (85.2%): 1,795 app reviews + 95 Reddit items across 22 threads + 10 article paragraphs (including Mint and Indian Express) | 30 items: 19 app reviews (3 Apple, 16 Play) + 10 Reddit comments + 1 article paragraph (no YouTube comment mentions Google Pay) | 10 items: 5 app reviews (3 Apple, 2 Play) + 3 Reddit comments + 2 YouTube help comments |
| **What the evidence is about** | App reviews: daily entry limits, ads, Pro pricing, logging friction, some balance/simplify-debt doubt, some positive long-tenure use. Reddit/Mint: “where the shared record lives”, awkwardness reframing, group practices around it | Almost all included reviews are a **2026 wave** about split groups disappearing from the home screen, pending splits buried, no central list, no notification when requested; one positive office outing review | Requests: send-reminder button (notifications ignored), log “advance” pool, member pays merchant from group, consent before adding, delete/exit split; YouTube comments show confusion about money going into a split or missing from balance |
| **Core problem the evidence points to** | The gap between recording and clearing: logging friction, awkward chase, unclear clearing norms, trust in balance; also strong coupling to couples/trips/flatmates | Pending-split visibility and retrieval; continuity of the record | Control/consent/legibility of split money; advance/pool flows |
| **Strength for the brief** | Deepest behavioural evidence and a clear, non-payment problem to prototype (clarity of who owes what and why; fairness rules; expected clearing norm). Rich real quotes across all Part 1 questions | UPI-native context and a concrete “pending split visibility” problem, but only 19 reviews and no India-specific split-behaviour depth | Same UPI context but only 5 reviews + a few YouTube comments; too thin to validate a problem for a PM case |
| **Weakness of the evidence** | Splitwise reviews skew heavily to monetisation (49.4% 1★; “limit/subscription/ads” dominate); Reddit is complaint-skewed; risk of building “a better free Splitwise” feature list rather than a settlement-rate intervention | Reviews capture a UI-change backlash; no settlement-timing narratives; product is a general payments app, not a dedicated splitting tool; MVP cannot change payments/UPI | Weakest volume; high risk that findings are anecdotes; product is a general payments app |
| **Fit with constraints** | A tracking/clarity MVP around Splitwise-style shared records is natural (no payment, no reminders); user data upload also fits the engine | A visibility MVP for pending groups would have to be a separate read-only layer since we cannot alter Google Pay | Same, plus more finance-adjacent features we cannot build |
| **If chosen, the MVP question would be** | “Can an AI-generated, plainly explained, auditable ‘who owes what and by when’ record with explicit group rules reduce ambiguity and help groups clear within 7 days without any reminder being sent?” | “Can a standalone pending-splits assistant make unpaid group expenses findable and clear again?” | “Can an assistant clarify split deductions, advances and consent?” |

**AI interpretation and recommendation (for the user to accept or reject).**
- **Recommended product: Splitwise.** It has by far the richest India-specific evidence across all nine Part 1 questions, including thousands of first-hand reviews and 22 Reddit threads that speak directly to the recording–settling gap, and it allows an MVP that is clearly additive (clarity, fairness rules, audit view, expected clearing norm) rather than a payment feature. The target user is the recurring payer/tracker in flatmate, friends and trip groups.
- **Honest trade-off.** Splitwise’s own app-review evidence is skewed toward monetisation and entry limits, which is a *logging-friction* problem adjacent to settlement, not the settlement-rate problem itself. If the goal is to showcase an India-UPI-native context, Google Pay is defensible on theme (pending split visibility) but weak on evidence volume; PhonePe is weaker still. Picking Google Pay/PhonePe would require more targeted public data collection and a different MVP that still avoids payments.
- **What is not decided by evidence.** None of the three can be shown to have worse or better 7-day settlement rates. This is a judgment call about where the problem is best evidenced, most testable under the constraints, and most credible in a PM case.

---

## 8. Hypotheses for primary research (survey and 5–6 interviews)

The brief requires primary research with people who shared an expense in the last 3 months, mixing fast and slow settlers and more than one group type; no UPI IDs, bank details, payment screenshots, phone numbers or group-member names.

| # | Hypothesis (untested) | How to test | What would falsify it | Supports |
|---|---|---|---|---|
| **H1** | People add expenses mainly to make the claim impersonal/legitimate and to remember fairly; their expected next step is to know how and when to clear it, not to see analytics. | Survey: rank reasons for logging; interview: walk through last shared expense. | Arithmetic/memory or analytics rank top; users don’t care about a neutral record. | KF1, Q1, solution framing |
| **H2** | Logging lag (expenses entered days later) is a material part of apparent time-to-settle. | Survey: for the most recent shared expense, ask when it was paid, when it was recorded, when the balance cleared. | Most are recorded same-day and the gap is negligible. | KF1, Q2, metric anchor choice |
| **H3** | Users judge “late” against their group’s clearing norm (weekly/monthly/end-of-trip), not a universal 7 days; a deliberate monthly cycle is not experienced as a problem. | Survey: ask the group’s expected clearing point and whether the last expense cleared by when expected; interviews probe feelings at day 7. | Fixed 7-day expectations dominate regardless of norm. | KF1, KF2, Q2, Q3 |
| **H4** | Cash-flow timing (salary date, disclosed cash crunch) explains a substantial share of late settlement. | Survey: reasons for the last delay (multiple choice + open text); interviews with slow settlers. | Most late cases have no timing reason and are attributed to unwillingness/forgetting. | KF2, Q3, risk of misreading delay |
| **H5** | A pre-agreed settlement trigger/date (fixed at logging time) reduces perceived lateness and chasing more than reminders do. | Interview concept probe; MVP A/B: prompt user to choose a clearing point when recording; compare perceived clarity and self-reported timeliness. | No difference, or users find agreed dates controlling/awkward. | KF2, KF3, MVP feature |
| **H6** | Offsets and netting are common; “settled” should mean balance cleared/adjusted, not payment sent. | Survey: how the last balance was actually cleared (payment, offset, turn-taking, write-off, still open). | Direct payment is the overwhelmingly dominant mode. | KF1, Q4, metric definition |
| **H7** | Recurring payers/trackers are the most willing adopters, but late payers/quiet members must be included in testing for the product to help the group. | Recruit both roles for MVP test (≥3 target users); compare value ratings. | Only payers see value; late payers find it useless or intrusive. | Q5, KF3, MVP test design |
| **H8** | Public-post self-selection massively overstates the share of “always pays” users; surveys will show a more mixed role distribution. | Survey: “In your main group, who usually pays first?” (self, rotating, someone else, varies) and “who usually settles last?”. | Nearly all respondents say “me, always”. | Q5, target segment sizing |
| **H9** | An auditable, visible breakdown (who paid, for whom, rule applied, running balance) increases trust and reduces disputes. | Interview reactions to prototype; MVP task: user checks a balance against their own messy note; measure confidence and errors. | Users only want the net number; breakdown adds noise. | KF6, Q6, MVP feature |
| **H10** | The tolerable boundary is a neutral, self-initiated record; demand-like nudges or being added without consent trigger backlash, especially for couples. | Interview: reactions to wording “X owes you ₹Y” vs neutral summary + expected date; probe couple scenarios. | Users want direct demand-like messaging and public visibility; couples accept debt framing. | KF3, KF5, Q7, compliance with constraints |
| **H11** | Fair-rule clarity (common vs personal, fixed vs usage, guests, subgroups, leavers) is the most consistently unmet need across flatmates and trips. | Interviews across flatmates and trip-goers; survey ranking of ambiguities encountered. | Rules are not a pain; only speed of repayment matters. | KF4, Q8, Q9, AI extraction design |
| **H12** | Under the brief’s constraints, clarifying rules and expected clearing norms with an auditable balance can improve 7-day settlement among already-cooperative groups, but cannot move chronic free-riders. | MVP test with ≥3 users on a real task: compare pre/post clarity and self-reported ability to clear within their norm; no claims of causal lift from a tiny sample. | No change in clarity or reported clearing; or harm/confusion. | Overall solution rationale and success-metric design |

---

## 9. Implications for the primary research and next steps

**Design implications from the evidence.**
- **Recruit by role and by clearing pattern, not only by app use:** include at least one recurring payer/tracker, one occasional payer, and one person who has been the late settler; mix flatmates/hostel, friends/meals, trip, and (if relevant) couple households; at least one non-Reddit and ideally non-metro voice, since the public corpus is urban/English-Hinglish and tech-skewed.
- **Anchor questions on the most recent shared expense** (paid date → recorded date → expected clearing point → actual clearing date and mode → whether anyone had to ask → how it felt). This directly tests H2–H6 and avoids recall over months.
- **Ask about the ask, carefully and non-judgmentally:** who raised it, wording, channel, reaction; and “has anyone ever asked you to pay, and how did that feel?” to get the late-settler side that public posts lack.
- **Probe rules before tools:** common vs personal, fixed vs usage, guests, people who leave early, pools/advances, personal items in trip groups. Show a concrete ambiguous case and ask how they resolved it last time.
- **Do not collect** UPI IDs, bank details, payment screenshots, phone numbers, group-member names, or screenshots of chats. Record amounts only as ranges if needed; use pseudonyms for people in narratives.
- **Concept probes must respect constraints:** no reminders to debtors, no rewards, no payment features. Test the neutral-record + explicit-norm concept (H5, H9, H10) and the wording before any build.

**What is still missing before the submission (not started):**
1. Product choice (Splitwise / Google Pay / PhonePe) — needed to focus the golden set, MVP and deck.
2. Hand-labelled golden set (~20 items) with agreement and failure analysis, and 2–3 rejected/corrected AI outputs for the Evidence Log.
3. Primary survey + 5–6 interviews (with the safeguards above).
4. MVP build using the engine with a designed LLM prompt/context/structured output, public deployment, and a real-task test with ≥3 target users.
5. Public Evidence Log page and the 10-slide PDF deck (≤40 MB, title-message slide titles, accessible contrast, hyperlinked artefacts, named `NL_<Product>`).
6. Final validation that every number/quote cited in the deck resolves to the corpus and the Evidence Log.

> **Update 2026-12-25 (product locked to Splitwise).** Item 1 is done: the product is **Splitwise**. For item 2, a 22-item golden set was built (13 stratified-random + 9 targeted) from the Splitwise-scoped corpus, its labels were AI-drafted from the verbatim excerpts and then **confirmed as drafted by the study author on 2026-12-25** (single labeler, no label changes, no independent second annotator), and the frozen analyzer was run on it — timing 19/22 (random 13/13, targeted 6/9), evidence type 15/22, theme sets 10/22, 3 timing disagreements (G18–G20) that serve as the rejected/corrected AI-output cards. See [`GOLDEN_SET_EVALUATION.md`](GOLDEN_SET_EVALUATION.md) and the review record [`GOLDEN_SET_REVIEW_SHEET.md`](GOLDEN_SET_REVIEW_SHEET.md). Item 2 is done **to the extent of a small (n = 22) single-labeler set**; an independent second annotator is still missing, so describe the labels as "AI-drafted, author-confirmed" rather than independent hand-labels. This document itself remains the 2026-12-24 all-three-product synthesis; findings above are not rewritten for the product choice.

---

## Appendix A — Evidence index (every ID cited above)

Auto-generated from `data/research_corpus.json` at the time of writing. “Excerpt” is the first ~150 characters of the corpus row; full text, URL, author hash and metadata are in the corpus. IDs are content hashes; if the corpus is rebuilt, re-run the validation script to confirm they still resolve.

| Evidence ID | Source | Date | Type | Cited excerpt (start) |
|---|---|---|---|---|
| `RE-0139fd63` | RS059 | 2026-08-30 | forum_thread | So I met this guy around 1.5 years ago when we were living in the same PG. We became friends, but honestly, we weren't even that close.  He used to bo… |
| `RE-01f856ea` | RS004 | 2026-10-10 | app_store_review | This app should have a feature/section where all split groups can be managed. Now the order is based on recent activity and it's easy to miss a pendin… |
| `RE-022da486` | RS069 | 2026-12-14 | forum_comment | I prefer anyone paying the bill. If you have paid a lot and have liquidity issue, just back off and ask the group to pay, no looking at splitwise alwa… |
| `RE-02b5d55c` | RS006 | 2026-07-24 | app_store_review | Really intrusive, unskippable ads between every expense you enter. Enshittified |
| `RE-0442d737` | RS006 | 2025-03-02 | app_store_review | It used to be great. Now they are just greedy for monthly subscription and allow only 3 expenses per day. |
| `RE-09aa8340` | RS047 | 2024-07-28 | forum_thread | How do you split big expenses like setting up the kitchen, washing machine, fridge etc with people you rent out with, especially if it's with random p… |
| `RE-09baa0f7` | RS045 | 2024-06-09 | forum_comment | Huuuge. As a person that uses GPay and splitwise, GPay is much better honestly. |
| `RE-0c42687b` | RS069 | 2026-12-14 | forum_comment | I mean we all friends are comfortable to pay for each other as well but mostly we have an understanding by now that if it’s a group trip then each exp… |
| `RE-0d6f29f6` | RS026 | — | youtube_comment | split an group se kaise hataye |
| `RE-0df9add5` | RS062 | 2026-09-30 | forum_comment | Eewwww!!! Girl, stand up. Is this your husband or your flatmate? This sounds more like a roommate relationship than a husband-wife relationship. This … |
| `RE-104d47f1` | RS001 | 2026-10-18 | app_store_review | Terrible UX: Split groups keep disappearing! Why on earth do split groups vanish from the main screen? Whenever I need to settle or track group expens… |
| `RE-11534bc9` | RS055 | 2026-05-05 | forum_comment | Split wise is terrible app I hate it but my colleague refuses to try alternatives |
| `RE-11ab1a8a` | RS062 | 2026-09-30 | forum_comment | Lmaooo, is this satire? Are you going to use splitwise with your husband?  Edit - personally I would communicate and maybe have a joint account for va… |
| `RE-11ca50ba` | RS027 | 2025-03-19 | news_article | “My B-school friends went out yesterday, and the CA in our group sent this (Excel) sheet with the split. Kinda love it *laughing emoji*.” |
| `RE-12e9fe8c` | RS003 | 2021-03-16 | app_store_review | Excellent app for ppl living in sharing apartments/hotels, or who ever want to share their expenses equally between group of friends or families membe… |
| `RE-14ed0501` | RS069 | 2026-12-13 | forum_comment | We generally keep a Numbers (~Excel) file, enter all our trip expenses in that file, and settle it after the trip ends. Most of our expenses go throug… |
| `RE-1559244b` | RS027 | 2025-03-19 | news_article | Prabhu’s now-viral tweet—nearing a million views—indicates that Splitwise is perhaps the go-to app for expense tracking among young urban Indians. Bet… |
| `RE-172fa6a6` | RS062 | 2026-09-30 | forum_comment | Yep, my husband and I have split bills for dates when we’re tight in our personal finances as well as pay in full. Vacations are always a 50/50 split. |
| `RE-196da908` | RS043 | 2023-12-19 | forum_comment | Use SplitZ . It's simple to use and you can import your data from splitwise as well. |
| `RE-1bcb66cc` | RS012 | — | youtube_comment | Anna split chesaka money account Loki add katledu |
| `RE-1d1d4646` | RS066 | 2026-11-24 | forum_comment | Depends on the group of friends some genuinely despise splitting every expense so we broadly take turns paying for stuff.  With most welcome use Split… |
| `RE-1e2288ca` | RS030 | 2026-05-01 | product_blog | A 4-day Goa trip with 8 friends generates 25–40 shared expenses. Done badly, it ends in a WhatsApp argument and someone paying way more than their sha… |
| `RE-1ee4947c` | RS023 | — | youtube_comment | Interesting... It almost feels like a You vs Them with this approach IMO. Personally, i view it as "we are one team". your money = my money, my money … |
| `RE-2003955f` | RS070 | 2026-12-19 | forum_comment | You are missing the human factor here. You have good people in your circle and hence you are unable to imagine free loaders who don't want to pay. So … |
| `RE-2566f0d2` | RS069 | 2026-12-13 | forum_comment | Splitwise - update the transactions when they happen, whoever is most negative pays the next bill. Works like a charm. |
| `RE-2945fd36` | RS041 | 2023-02-19 | forum_comment | You should use splitwise and clear your dues periodically. Avoids awkward conversations like this. |
| `RE-2c47a4aa` | RS003 | 2019-03-19 | app_store_review | Hello Team,  Your application is very good and also easy to manage but i wish that in your next update paytm or any other payment option in “settle up… |
| `RE-2d57f8ba` | RS070 | 2026-12-19 | forum_comment | It's a good halfway point, no?  At least there's a written record of the money owed. It's not a guarantee tool. But at least it's a nudging tool.  It'… |
| `RE-301a8cfd` | RS069 | 2026-12-13 | forum_comment | I am the person in my group who tracks expenses during the trip. I usually do it on Splitwise and try to do it the same time the expense happens or el… |
| `RE-31e84c27` | RS041 | 2023-02-19 | forum_thread | I am in first year of college and i stay in nearby PG we are 3 in a room , we frequently go out together to eat outside and sometimes we order online … |
| `RE-33f2ad4e` | RS054 | 2026-02-25 | forum_comment | Although I am just a teen, but I also feel shy when asking to split. Luckily, my father earns good so it's not a problem even if I pay the whole amoun… |
| `RE-34c66e3a` | RS006 | 2026-09-13 | app_store_review | Can't add any more expenses today with free account. Horrible. |
| `RE-361dcd44` | RS005 | 2026-07-03 | app_store_review | It's a totally amazing application. I wanna add something to be developed in phone pay's SPLIT Expenses section. You should add a delete button and ex… |
| `RE-378a8fce` | RS069 | 2026-12-14 | forum_comment | randomly anyone can pay within the group, share the upi ss on whatsapp group with remarks and then after trip, divide the total group payments by tota… |
| `RE-37df56b6` | RS006 | 2019-07-01 | app_store_review | App is not reliable. Dev might want to check again the computation behind the simplified debt. Here's the scenario. Friend 1owes friend 2 php1000. Fri… |
| `RE-38c352a8` | RS059 | 2026-09-02 | forum_comment | Bhai i am owed 25k… and i just decided to let it go and stopped talking completely. I got fed-up by the constant calls i had to make asking for money. |
| `RE-3ac908ac` | RS064 | 2026-10-30 | forum_thread | Hey folks,  Splitwise is basically unusable now with all the daily limits and aggressive paywalls.  I’m looking for an Indian-made expense-splitting a… |
| `RE-3c3076a2` | RS006 | 2024-07-14 | app_store_review | Edit: my opinion has changed. I still use this app, mainly because I am tied to it now, but the way they are forcing people to pay is pathetic. I unde… |
| `RE-3d858d22` | RS011 | — | youtube_comment | Bhai yaar ye App sirf expenses allow karti hai.... But hum log to nikal ane se pehele contri. Collect karte hai uska kya... |
| `RE-3f4150d8` | RS004 | 2026-10-23 | app_store_review | The new update made groups with pending split amounts disappear from the top. Groups with unpaid split amount should always stay pinned or highlighted… |
| `RE-3f738ea1` | RS070 | 2026-12-18 | forum_comment | Pay via CC, get Cashback, put it on Splitwise.  Chase them shamelessly. |
| `RE-3fc6357b` | RS046 | 2024-07-02 | forum_comment | Thanks for your reply. As you said and from research in YouTube I found PhonePe has all the features I have desired. Just tried and tested PhonePe and… |
| `RE-4002f129` | RS066 | 2026-11-23 | forum_thread | Group here can be friends or acquaintances like colleagues. Major costs of stays and trains/flights I guess everyone gives their part, but there are c… |
| `RE-429c2385` | RS070 | 2026-12-18 | forum_thread | M28 - Lately, I’ve been finding myself avoiding going out with friends because I genuinely dread the awkwardness when the bill arrives.  It’s not that… |
| `RE-42a291fa` | RS048 | 2024-09-27 | forum_comment | Pati patni bc splitwise kar rahe h. Shaadi kyu kare the ?? |
| `RE-436321c6` | RS069 | 2026-12-13 | forum_thread | The small UPI payments are easy to forget by the time everyone gets home. I want something that works when two people also do a few things separately … |
| `RE-4987ea3e` | RS062 | 2026-09-30 | forum_comment | We only use Splitwise for vacations , that’s it. Everything else is combined income/expenditure - chores are divided. |
| `RE-49e05bd6` | RS009 | — | youtube_comment | Agar dusre ne hame split add kiya ho to kaise dilet kare |
| `RE-4cfa136c` | RS002 | 2026-11-30 | app_store_review | Please show the total group expense on the dashboard. Also, add an option to log 'Advance' money collected from group members—so expenses can be deduc… |
| `RE-53163f15` | RS046 | 2024-07-02 | forum_comment | Splitwise could be a good option for you, although it lacks a payment request feature. It keeps track of how much each person owes and allows you to c… |
| `RE-53f2535b` | RS002 | 2025-03-28 | app_store_review | Hi, PhonePe, your split a bill feature is quite good but please add a send reminder button to remind the people. It’s very hard to let people know tha… |
| `RE-5765edb4` | RS006 | 2018-09-25 | app_store_review | I have been living with my friends in an apartment for the last 5 years now, and I think splitwise is one of the best utility apps. So easy to split f… |
| `RE-5c42b0f7` | RS043 | 2023-12-18 | forum_thread | For those who have not heard or used this app before, this app let's you split bills and expenses with a group. You can also manage expenses in differ… |
| `RE-5d321efe` | RS042 | 2023-08-15 | forum_comment | I once uttered the word splitwise and they reacted like i just said some bad word or something |
| `RE-5dac2fee` | RS042 | 2023-08-15 | forum_comment | Ippa elam GPay la ye split pannikalam. |
| `RE-5f718f49` | RS069 | 2026-12-14 | forum_comment | Splitwise or settle up app.  Cleanest way. Everyone installs the app, so everyone can see who paid for what. |
| `RE-64ab3c11` | RS068 | 2026-12-11 | forum_thread | just got back from a 9 day trip with three close friends from college and honestly i need a 6 month break from all of them. before we left everybody s… |
| `RE-65b34bcb` | RS042 | 2023-08-15 | forum_comment | Use splitwise  Just keep adding bills and send a weekly reminder via the app but share it via whatsapp instead. |
| `RE-66508c41` | RS027 | 2025-03-19 | news_article | This is a Mint Premium article gifted to you.Subscribe to enjoy similar stories. |
| `RE-69fd8996` | RS045 | 2024-06-08 | forum_thread | like, I have 2 friends groups.. one is friends from my school time and are really close to me.. so here we usually split things unevenly based on who … |
| `RE-6af76f77` | RS069 | 2026-12-19 | forum_comment | I'd record expenses as they happen, but settle at the end. For each expense, just note who paid, how much and who participated. That last detail makes… |
| `RE-6f0920b5` | RS042 | 2023-08-15 | forum_thread | 23M, Have reached a point where the friends count reach single digit and have become the only people I can hangout with. Now everytime we go somewhere… |
| `RE-6fccccf5` | RS023 | — | youtube_comment | If a man made 200k and the woman made 100k, would women be OK with say a 80% man /20% woman expense split? That way she can use the rest of her money … |
| `RE-702dbb3a` | RS067 | 2026-12-05 | forum_comment | Have a conversation with your friend. Like man this is the bill in my months and this is the bill when he has been here all day. I have not been here … |
| `RE-712d1217` | RS070 | 2026-12-18 | forum_comment | This. I dont think in 6years i had a single conversation with any of my friends i go out with about money / paying their share. Just put it on splitwi… |
| `RE-713ed2e7` | RS045 | 2024-06-09 | forum_comment | There is an option in gpay to split expenses. Just create a group and split your expenses there, just mention what this split was for. This really wor… |
| `RE-71f9d7eb` | RS041 | 2023-02-19 | forum_comment | we 6 people shared 3 rooms in a house.we used splitwise . it ws actually nice .just enter how much you spent and how many people were involved. do it … |
| `RE-73c140e3` | RS055 | 2026-05-05 | forum_comment | The only reason I would look for an alternative for Splitwise as an Indian would be the daily limits that has been put in place. Even edits are counte… |
| `RE-7511f73f` | RS050 | 2024-11-10 | forum_thread | I and my friend had such a roller coaster settling our balances from April 😂😂 We had been pushing it off for months because we both didn’t want to fac… |
| `RE-7ac03bb5` | RS059 | 2026-09-04 | forum_comment | Bhai bole ja raha not about the money not about the money lekin fir 500 bhul bhi nahi pa raha, bro idk what you do but 500 is not the amount jiske liy… |
| `RE-7ee9491b` | RS041 | 2023-02-19 | forum_comment | Same happened with me. After that I stopped paying first. Let them pay first you settle it later on |
| `RE-81cf06d9` | RS041 | 2023-02-19 | forum_comment | Had the same issue with my roommate - ill remind him but if he doesnt pay by the end of the month ill just deduct that amount from my rent share. - he… |
| `RE-850cbdfa` | RS072 | 2022-03-10 | forum_comment | I have shared apartment with friends and strangers. With friends it has been easier for me. There was an understanding. Whatever we spend for the hous… |
| `RE-87b8207a` | RS072 | 2022-03-10 | forum_comment | I live with my friends. Since we all joined the company together from college, our salaries are more or less similar, so we've never had financial imb… |
| `RE-87ed4253` | RS001 | 2026-10-23 | app_store_review | Not able to find the groups with pending splits anymore. There’s no track of it. Everything i have to search for the group name. What if i missed it? … |
| `RE-88ef63d9` | RS011 | — | youtube_comment | And if on a trip I don't want to split an invoice, but invite this invoice, but I want to register it that is paid by me and nobody owes me anything, … |
| `RE-89449a7d` | RS047 | 2024-07-28 | forum_comment | You could split all expenses and when somebody moves out, you can charge his/her replacement a one time setup cost for these expenses |
| `RE-89c47f9c` | RS070 | 2026-12-19 | forum_comment | We have simplify debt enabled, so we never really “pay” each other explicitly. It just keeps getting adjusted as someone else picks the tab next time.… |
| `RE-8b13ab93` | RS041 | 2023-02-19 | forum_comment | gpay has split option |
| `RE-8bb6feda` | RS004 | 2026-12-13 | app_store_review | Thank you for adding the "split expense in a group" feature. I used this feature to track team outing expense in my office and now my manager thinks I… |
| `RE-8c60e707` | RS070 | 2026-12-18 | forum_comment | When people don't want to pay, they won't settle Splitwise either... |
| `RE-92440a95` | RS006 | 2024-12-21 | app_store_review | Being forced to consider an alternative after having used Splitwise for more than 7 years. Restricting the most basic operation of adding new expenses… |
| `RE-94bf7a2e` | RS017 | — | youtube_comment | Mujhe kisi ne 50 rupay diya tha. Lekin bank balance mai 50 rupay kam dikha raha hai? Jub screenshot dekha uha par split or phone pe likha tha. |
| `RE-9553a631` | RS010 | — | youtube_comment | Bhai nhi mere phone pe number pe 1000 ped kiya per wo split me chla gya hai aur bolta hai Main nhi janta hu iska koi upay bto do bhai 🥹🥹 |
| `RE-9584df9e` | RS049 | 2024-10-21 | forum_thread | I have a huge friend circle. For any payment splitting, tracking and settlement, we use Spltwise.  I am a kind of person who generally gets forward to… |
| `RE-959f0b3b` | RS055 | 2026-05-05 | forum_thread | Started building Hisaab six months ago thinking "Splitwise has bad UPI integration, this should be easy." Six months later, here's everything I undere… |
| `RE-97866c35` | RS066 | 2026-11-24 | forum_comment | When i used to go on group trips with friends earlier (10-15 years back) we would all contribute money to a pool and pay all bills from there. So if t… |
| `RE-9941b0c7` | RS056 | 2026-06-04 | forum_comment | married couple; we vibecoded (any basic model works now) a splitwise alternative that can only be used by us. added a to-do list to it as well for hou… |
| `RE-9baddf34` | RS006 | 2018-09-16 | app_store_review | It would be great if I can split the bill with just the name of people only without requiring their email or phone number. So it will surf as my perso… |
| `RE-9bda74f4` | RS072 | 2022-03-10 | forum_comment | I share my apartment with 3 other girls so we are four living together, rent is straight up split by us when we are paying. So we all pitch in around … |
| `RE-9cbb1fa2` | RS001 | 2024-04-12 | app_store_review | An option to list Google Pay split groups is much needed, along with a feature to display overall spending and debts across all groups. Additionally, … |
| `RE-9cee00c8` | RS049 | 2024-10-21 | forum_comment | Couple of thousand aint cheap. Call them one day and be like need money urgently, so just following up on people who already owe me before borrowing. |
| `RE-a01a9041` | RS047 | 2024-07-28 | forum_comment | Doesn't always work, you are at loss if you sell while moving out. If you sell to your ex-roommates, again it is a messy conversation. |
| `RE-a0ccd2d9` | RS054 | 2026-02-25 | forum_thread | I usually meet my friends on weekends at cafe, restaurant. We’ve been friends for 5-10 years. Everyone has a good job and is financially stable…most o… |
| `RE-a38796d2` | RS062 | 2026-09-30 | forum_comment | First thing - understand each other's money mindset. Decide whether it is going to be "your money and my money" or "our money".  There's no wrong answ… |
| `RE-a5ecaf53` | RS070 | 2026-12-18 | forum_comment | Yes. Plus you get labelled as that "chindhi" jo chhoti chhoti cheezo ka hisaab rakhta hai. Not worth the effort. |
| `RE-a6814c1c` | RS006 | 2022-11-02 | app_store_review | I really love this App, is super helpfull. Just saying "please pay u and put it on splitwize" is priceless, I just made a trip with 20 people super ea… |
| `RE-aa6579b6` | RS048 | 2024-09-27 | forum_comment | I can't comment on how much you should contribute to expenses and investments compared to your wife because that is something you need to decide betwe… |
| `RE-abb407e9` | RS003 | 2022-11-01 | app_store_review | A boys trip with 6 folks over 4 days was a breeze in settling dues and tracking the same. No more clunky excel sheets and brain gymnastics. Well done … |
| `RE-af71bc12` | RS056 | 2026-05-15 | forum_comment | Married couple, we split. Have been using splitwise for a few years now. It has all the functionalities we require. |
| `RE-b08c07fc` | RS066 | 2026-11-29 | forum_comment | Ever heard of Splitwise? We create one for every trip. And then settle up at the end of the trip. |
| `RE-b154817e` | RS047 | 2024-07-28 | forum_comment | This. Complete ownership. And someone pointed out what if someone breaks it, if they try to evade it, you get it fixed by yourself and add it to split… |
| `RE-b365db60` | RS049 | 2024-10-21 | forum_comment | If you guys have a common WhatsApp group, just put the message there that guys please clear up the splitwise debts, need the money! I usually do that.… |
| `RE-b381c6e2` | RS053 | 2025-11-27 | forum_comment | Equitable distribution is fair when one person makes significantly more than their partner. So if your income is 65:35, you should split expenses 65:3… |
| `RE-b4c52bc7` | RS047 | 2024-07-28 | forum_comment | What we did is - we setup kitchen and divided the cost equally.. Whenever someone moves out, he get the amount back after deducting 5% depreciation co… |
| `RE-b5ac1a9b` | RS006 | 2023-11-04 | app_store_review | What a step back after the recent update. The app used to be amazing, but now there is a limit on the number of expenses you can upload daily + you ha… |
| `RE-b60e6717` | RS047 | 2024-07-28 | forum_comment | Rent everything from the likes of Rentomojo and split the rent. When someone leaves, mo liability, no ownership |
| `RE-b66b2619` | RS027 | 2025-03-19 | news_article | Its popularity persists despite major payment platforms like Google Pay incorporating group bill-splitting features. Even with its limitations, which … |
| `RE-ba4f7590` | RS070 | 2026-12-18 | forum_comment | Create a group in phonepe and split the expense. App itself keeps sending notifications to settle the balance. |
| `RE-bc2bfea2` | RS061 | 2026-09-24 | forum_comment | if you dont want to use any app then simplest way is to give individual contri to one person - eg for 5 people - 2000 each to a single person (total 1… |
| `RE-be903164` | RS053 | 2025-11-27 | forum_comment | Up until 6 months ago I was earning 1.5 times what my husband was earning. Right now my husband earns about twice what I earn.  All the money that com… |
| `RE-c444f791` | RS070 | 2026-12-18 | forum_comment | Yes Splitwise works in college or if you have a roomate where you see the person daily and you keep buying stuff for the home etc, but not when you me… |
| `RE-c70fe6a4` | RS070 | 2026-12-18 | forum_comment | Sounds like you need to change your friend group. People advising to start using splitwise forget that it doesn't pay you money automatically, friends… |
| `RE-c8442602` | RS027 | 2025-03-19 | news_article | Shreevar Chhotaria, 27, has been using Splitwise since 2017 when he was a college student in Pune, sharing a rented apartment with five friends. “Ever… |
| `RE-c9287196` | RS055 | 2026-05-06 | forum_comment | Why do I need a different app for managing splits? Me and my friends have been using the Google pay split option for so long. It has all the basic fea… |
| `RE-c95d8d25` | RS036 | 2026-05-10 | product_blog | India is a UPI-first country. More than 18 billion UPI transactions happen every month. And for most Indian couples, UPI is the primary mechanism for … |
| `RE-d2b19234` | RS050 | 2024-11-10 | forum_comment | Of course. We have used Splitwise in the past for other expenses like restaurant bills or while travelling together. I have added an edit explaining w… |
| `RE-d2e0d555` | RS006 | 2018-12-10 | app_store_review | I use this app with family to split day by day expenses and with friends to split travel expenses. App counts with a feature that allows to take recip… |
| `RE-d32d5814` | RS005 | 2026-08-04 | app_store_review | Please improve the Split Payment feature by requiring user permission before adding anyone to a group or sending a split payment request. Add privacy … |
| `RE-d4d4b391` | RS004 | 2026-12-06 | app_store_review | Request to provide a filter to search for split expense groups I am straining my brain to search for unpaid payments and unpaid receivables, but no si… |
| `RE-d95bf294` | RS045 | 2024-06-08 | forum_comment | We usually split it equally among the group. If it's like a scenario where only some people have eaten and the rest have not,Only the ones who have ea… |
| `RE-de75a982` | RS027 | 2025-03-19 | news_article | Splitwise has made trip planning easier for Gauri Bansal, a product and strategy manager at a consumer internet company. A user for nearly a decade, s… |
| `RE-df94465c` | RS056 | 2026-05-14 | forum_thread | How do you and your partner actually track shared expenses — not just splitting bills, but the messy in-between?  Most apps assume money is either ful… |
| `RE-dfcf8992` | RS049 | 2024-10-21 | forum_comment | Next time, make sure you settle up within a week. Anything more, and they forget all the fun they had and only remember you asking them money. |
| `RE-dfd87307` | RS027 | 2025-03-19 | news_article | Founded in 2011 by Jonathan Bittner, Marshall Weir and Ryan Laughlin, Splitwise is a US-based expense-sharing platform with over 10 million Android do… |
| `RE-e11601e6` | RS062 | 2026-09-30 | forum_comment | You can havea common account for family and use it to pay family expenses. Each month everyone contributes to it.  Since we use upi, and it can be att… |
| `RE-e553e6f9` | RS042 | 2023-08-15 | forum_comment | My friends LITERALLY insist me to use this app called Splitwise  You just enter payment stuff and it automatically sets off against payables and shows… |
| `RE-e8c6c069` | RS054 | 2026-02-25 | forum_comment | You can create a group in google pay and start splitting future bills in it. This is a subtle way of asking them to pay their fair share without makin… |
| `RE-eaadd636` | RS045 | 2024-06-08 | forum_comment | Use splitwise. It's less awkward when it becomes a habit to track all group expenses in splitwise. |
| `RE-efa7ffba` | RS052 | 2025-03-30 | forum_comment | She hasn’t bothered to pay ONCE? Sometimes it’s kabhi vo dede kabhi main one by one depending on bill or mann se but if amt is more we split (i direct… |
| `RE-f0d2a70c` | RS068 | 2026-12-11 | forum_comment | Bad friends. My last group trip was 12 people and we used Splitwise and every balance was paid within an hour of the final receipt being entered. But … |
| `RE-f12793c9` | RS028 | 2023-11-14 | news_article | Splitting costs with friends or roommates can easily lead to confusion, disagreements, and accounting headaches. Thankfully, there are now a variety o… |
| `RE-f1301e88` | RS046 | 2024-07-02 | forum_comment | You can create group in Phonepe, and split expenses there. And you can settle payment there itself via UPI.  Splitmyexpenses is an open-source option,… |
| `RE-f9f05713` | RS048 | 2024-09-27 | forum_comment | Lesson 1: how to split expenses  Find out the average rent in your neighborhood of comparable apartment and add that to you take home. You wife can sp… |

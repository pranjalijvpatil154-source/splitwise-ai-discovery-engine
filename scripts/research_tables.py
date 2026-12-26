#!/usr/bin/env python3
"""Build human-readable tabular versions of the India shared-expense research corpus.

Inputs (read-only):
    data/research_corpus.json     # sources + evidence
    data/research_manifest.json   # raw counts by source key

Outputs:
    data/research_tables/00_sources.csv
    data/research_tables/01_all_evidence.csv
    data/research_tables/02_app_reviews.csv
    data/research_tables/03_reddit_posts.csv
    data/research_tables/04_reddit_comments.csv
    data/research_tables/05_youtube_comments.csv
    data/research_tables/06_articles.csv
    data/research_tables/07_key_findings.csv
    data/research_tables/08_part1_questions.csv
    data/research_tables.xlsx     # one sheet per table + README (requires openpyxl)
    docs/RESEARCH_TABLES.md       # schema, counts, samples and the synthesis tables

Why separate tables with different columns?  The research corpus mixes four source
families (app reviews, Reddit, YouTube comments, articles) that do not share a
schema: a rating only exists for app reviews, a subreddit/depth only for Reddit,
a video id only for YouTube, and so on.  Each family therefore gets its own sheet
with only its meaningful columns, plus a union "All Evidence" sheet for filtering.

Usage:
    py scripts/research_tables.py
"""
from __future__ import annotations

import csv
import json
import re
from collections import Counter
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
CORPUS = DATA / "research_corpus.json"
MANIFEST = DATA / "research_manifest.json"
OUT_DIR = DATA / "research_tables"
OUT_XLSX = DATA / "research_tables.xlsx"
OUT_MD = ROOT / "docs" / "RESEARCH_TABLES.md"

ILLEGAL_XML = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")
SAFE_TEXT_LIMIT = 32000  # Excel hard limit is 32,767 characters per cell


# ---------------------------------------------------------------------------
# Small helpers
# ---------------------------------------------------------------------------

def as_text(value) -> str:
    if value is None:
        return ""
    if isinstance(value, (list, tuple)):
        return "; ".join(str(v) for v in value)
    if isinstance(value, bool):
        return "true" if value else "false"
    return str(value)


def xml_safe(text: str) -> str:
    text = ILLEGAL_XML.sub("", text)
    if len(text) > SAFE_TEXT_LIMIT:
        text = text[:SAFE_TEXT_LIMIT] + " …[truncated for spreadsheet safety]"
    return text


NUMERIC_RE = re.compile(r"^-?\d+(?:\.\d+)?$")


def xlsx_value(value, numeric: bool):
    """Return a real number for numeric columns (so Excel sorts/filters them as numbers).

    Blank values stay blank; non-numeric leftovers (e.g. a YouTube like count shown as " ")
    are kept as cleaned text rather than coerced.
    """
    if numeric:
        if isinstance(value, bool) or value is None:
            return ""
        if isinstance(value, (int, float)):
            return value
        text = str(value).strip().replace(",", "")
        if NUMERIC_RE.match(text):
            return int(text) if "." not in text else float(text)
        return xml_safe(text)
    return xml_safe(as_text(value))


def md_cell(text: str) -> str:
    return as_text(text).replace("|", "\\|").replace("\n", " ").strip()


def csv_write(path: Path, headers: list[str], rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=headers, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow({h: as_text(row.get(h, "")) for h in headers})


# ---------------------------------------------------------------------------
# Synthesis tables (from docs/RESEARCH_FINDINGS_INITIAL.md — every ID resolves
# in data/research_corpus.json; the validation in the build checks this)
# ---------------------------------------------------------------------------

KEY_FINDINGS = [
    {
        "finding_id": "KF1",
        "finding": "Recording is not settling — the 7-day metric is decided after logging, and logging itself is often delayed",
        "direct_evidence": (
            "“there's a written record of the money owed. It's not a guarantee tool. But at least it's a nudging tool.” [RE-2d57f8ba]; "
            "the app “doesn't pay you money automatically, friends still need to be chased for clearing their dues.” [RE-c70fe6a4]; "
            "a trip group “took us 2 days after the trip to just add everything” [RE-73c140e3]; "
            "clearing rhythms: monthly “monthly once settle pannuvom” [RE-e553e6f9], “every month end or whenever we get our salaries” [RE-850cbdfa], "
            "weekly [RE-71f9d7eb], end of trip [RE-b08c07fc], quarterly leftovers with simplify debt [RE-89c47f9c]."
        ),
        "ai_interpretation": (
            "The gap between adding and settling contains three clocks: logging lag, the group's intended clearing cycle, and follow-up lag. "
            "A 7-day metric must pin the anchor event (expense date vs record date) and separate deliberate rhythm (monthly/salary/trip-end) from slippage."
        ),
        "counter_evidence_or_limit": (
            "Some groups log as expenses happen [RE-6af76f77; RE-301a8cfd] and clear immediately or weekly [RE-d95bf294; RE-71f9d7eb]. "
            "Logging-delay accounts cluster in Splitwise free-tier complaints, so their salience may be inflated."
        ),
        "linked_hypotheses": "H2, H3",
    },
    {
        "finding_id": "KF2",
        "finding": "“Not paid yet” is often a timing/liquidity norm, not unwillingness — the app cannot tell the two apart",
        "direct_evidence": (
            "Paid for whole trips and “waited till next month for every one to settle (when salary arrives)”; friends “disclose upfront that they cash crunch and they would repay on next or next to next month's salary.” [RE-022da486]. "
            "Flatmates settle “every month end or whenever we get our salaries.” [RE-850cbdfa]. Couples: “kabhi vo dede kabhi main” [RE-efa7ffba]. "
            "Rent is pooled about ₹5k each [RE-9bda74f4]."
        ),
        "ai_interpretation": (
            "A recorded balance is an open item, not automatically an overdue debt. Counting deliberate salary-day or alternating-payment balances as late overstates the behavioural problem. "
            "The brief's rule not to assume delayed payment means unwillingness is directly supported."
        ),
        "counter_evidence_or_limit": (
            "Not all delay is benign: avoidance, defensiveness and free-riding also appear [RE-2003955f; RE-8c60e707; RE-0139fd63]. "
            "The corpus cannot say what share of late balances falls into each bucket."
        ),
        "linked_hypotheses": "H4, H5",
    },
    {
        "finding_id": "KF3",
        "finding": "The social cost of asking is the binding constraint — and the reminders users ask for are the thing the brief forbids",
        "direct_evidence": (
            "Roommate offended when asked: “will pay bro i remember your money” [RE-31e84c27]; “the bill just sits on the table until I eventually pick it up” and chasing is hated [RE-429c2385]; "
            "labels: “chindhi” [RE-a5ecaf53], “miser” [RE-69fd8996], “I dont want to look cheap” [RE-9584df9e]. "
            "Users ask for reminders/request: PhonePe “send reminder button” [RE-53f2535b], Splitwise “lacks a payment request feature” [RE-53163f15]. "
            "But “I have tried sending nudges through Spltiwise app and email reminders but no luck.” [RE-9584df9e] and “sometimes people ignore the notifications.” [RE-53f2535b]."
        ),
        "ai_interpretation": (
            "Reminders make sending easier but not receiving less offensive; existing nudges/notifications are ignored in these accounts. "
            "Under the brief (no automated reminders/nudges), the in-scope lever is a neutral, shared record and an explicit clearing expectation — not automated pressure on the debtor."
        ),
        "counter_evidence_or_limit": (
            "Reminder demand is genuine and repeated; some groups normalise chasing (“Chase them shamelessly.” [RE-3f738ea1]). "
            "No evidence on whether a better reminder would work — and it is out of scope regardless."
        ),
        "linked_hypotheses": "H5, H10",
    },
    {
        "finding_id": "KF4",
        "finding": "Low-stakes, frequent expenses (meals, outings) are the awkward core; trips have an end-point and settle better",
        "direct_evidence": (
            "Trips: “We create one for every trip. And then settle up at the end of the trip.” [RE-b08c07fc]; a boys' trip of 6 over 4 days was “a breeze” [RE-abb407e9]; 20-person trip manageable with group leaders [RE-a6814c1c]. "
            "Awkwardness is in recurring meals/outings: M28 avoiding going out [RE-429c2385]; always paying ₹500–1,000 [RE-a0ccd2d9]; “miser” label with new friends [RE-69fd8996]."
        ),
        "ai_interpretation": (
            "The 7-day goal is strained most in recurring social meals/groceries (small, ambiguous, no closing point), not one-off trips, which have a deadline, a defined participant list and a closing moment."
        ),
        "counter_evidence_or_limit": (
            "Trips also fail: ~₹40k owed after a trip [RE-7511f73f]; 2-day logging backlog [RE-73c140e3]; $2,600 card bill unpaid 12 days after return (non-India context) [RE-64ab3c11]. "
            "Small sums are both chased for a year (₹500 [RE-0139fd63]) and written off (₹25k [RE-38c352a8])."
        ),
        "linked_hypotheses": "H11",
    },
    {
        "finding_id": "KF5",
        "finding": "Couples mostly reject the debt-ledger frame; “shared expenses” for them means pooling, ratios, alternating or tracking — not receivables",
        "direct_evidence": (
            "Stigma: “Pati patni bc splitwise kar rahe h. Shaadi kyu kare the ??” [RE-42a291fa]; “I would actually call off the marriage if my partner puts up expenses on splitwise” [RE-11ab1a8a]; "
            "“Is this your husband or your flatmate?” [RE-0df9add5]; “Putting all shared expenses on Splitwise makes your whole relationship transactional.” [RE-a38796d2]. "
            "Alternatives: pooled money [RE-be903164], income ratio [RE-b381c6e2], vacations only / 50-50 [RE-4987ea3e; RE-172fa6a6], alternating payment [RE-efa7ffba], "
            "common expenses marked in Splitwise and cleared at the end [RE-e11601e6]. Tools assume all-shared or all-separate; a couple is “stuck on a shared Excel sheet for a year” [RE-df94465c]."
        ),
        "ai_interpretation": (
            "For couples a receivables ledger can create the relational problem it is meant to solve. The job is shared visibility and fair contributions (including non-cash ones), not 7-day settlement of a debt."
        ),
        "counter_evidence_or_limit": (
            "Some married couples use Splitwise for years [RE-af71bc12] or build their own tool [RE-9941b0c7]. Stigma quotes are Reddit opinions, not a survey. "
            "Non-India couples-video comments [RE-6fccccf5; RE-1ee4947c] are excluded from India claims."
        ),
        "linked_hypotheses": "Exploratory (couples interview probe)",
    },
    {
        "finding_id": "KF6",
        "finding": "People check and doubt numbers; trust comes from visibility and an audit trail, and it breaks when records vanish",
        "direct_evidence": (
            "Manual checks: pen and bill with initials [RE-87b8207a]; bills retained and attached — “Kisi k Mann mein doubt hone ka chance hi mat do. Keep it clear.” [RE-0c42687b]; UPI screenshots and remarks [RE-378a8fce]. "
            "Doubt: simplified-debt computation questioned [RE-37df56b6]. "
            "Disappearing records: “Split groups keep disappearing!” [RE-104d47f1]; “What if i dont remember the name?” [RE-87ed4253]; pending split buried after a week [RE-01f856ea; RE-3f4150d8; RE-d4d4b391]. "
            "PhonePe: money diverted to a split [RE-9553a631], not added to account [RE-1bcb66cc], balance ₹50 less [RE-94bf7a2e]; consent before adding [RE-d32d5814]; delete/exit split [RE-361dcd44]."
        ),
        "ai_interpretation": (
            "Trust = correctness/auditability + persistence/findability. Google Pay's stated problem is retrieval (pending items invisible unless you remember the group name); PhonePe's is control and legibility of money movement. "
            "Both erode the shared-record function."
        ),
        "counter_evidence_or_limit": (
            "Many users simply call the app easy without discussing verification [RE-5765edb4; RE-71f9d7eb]. No evidence quantifies whether trust failures delay settlement."
        ),
        "linked_hypotheses": "H9",
    },
    {
        "finding_id": "KF7",
        "finding": "UPI-native group splitting is widely mentioned but the public evidence on it is thin; payment rails are not the same as settlement discipline",
        "direct_evidence": (
            "Redditors recommend GPay split: “gpay has split option” [RE-8b13ab93; RE-c9287196; RE-713ed2e7; RE-09baa0f7]. PhonePe tried and called “spot on” [RE-3fc6357b]; group + UPI settlement [RE-f1301e88]. "
            "Mint says Splitwise remains “the top choice” despite GPay's group split (reported claim) [RE-b66b2619]. "
            "Direct public evidence is only 19 Google Pay + 5 PhonePe app reviews, dominated by a 2026 GPay wave about vanishing/buried pending splits [RE-104d47f1; RE-01f856ea; RE-3f4150d8]."
        ),
        "ai_interpretation": (
            "UPI apps own money movement and distribution, so group split is a natural first attempt. Their review evidence points to visibility/control failures, not to settlement norms. "
            "No comparison of settlement speed across products is possible from this corpus."
        ),
        "counter_evidence_or_limit": (
            "Volume is too small; the GPay review wave may reflect a UI change and complaint-biased feeds; nothing measures the share of split users per app. "
            "13 YouTube comments are mostly help/how-to questions, only 1 mentions GPay."
        ),
        "linked_hypotheses": "—",
    },
    {
        "finding_id": "KF8",
        "finding": "Public evidence is complaint-skewed and asymmetric across the three products, so it can frame the problem but not rank products or estimate rates",
        "direct_evidence": (
            "Splitwise accounts for 1,900 of 2,229 items by product scope (85.2%); 1,795 are Splitwise app reviews, of which 886 (49.4%) are 1★. "
            "Raw keyword presence in Splitwise reviews: limit 468 (26.1%), free 423 (23.6%), subscription 306 (17.0%), ads 164 (9.1%); settle 142 (7.9%), remind 13 (0.7%), roommate 29 (1.6%), upi 33 (1.8%). "
            "Examples: “allow only 3 expenses per day” [RE-0442d737]; “Can't add any more expenses today with free account.” [RE-34c66e3a]; “unskippable ads between every expense” [RE-02b5d55c]; “The paid tier is too expensive for me” [RE-92440a95]."
        ),
        "ai_interpretation": (
            "The Splitwise review stream mostly measures monetisation resentment and logging friction; Reddit/Mint supply most of the behavioural depth. "
            "Google Pay and PhonePe evidence is too thin to characterise their users. Product choice is a strategic trade-off, not a ranking."
        ),
        "counter_evidence_or_limit": (
            "Self-selected posters, partial Reddit captures, two flagged non-India sources (RS068, RS023), keyword screening not hand-verified per item. "
            "No rates, shares, product preference or causal effects can be inferred."
        ),
        "linked_hypotheses": "—",
    },
]

QUESTIONS = [
    {
        "q_id": "Q1",
        "question": "Why do people add shared expenses, and what do they expect next?",
        "short_answer": (
            "To make the claim impersonal, fair and remembered: a shared written record instead of mental math and awkward asks. "
            "They expect a correct net position, the fair split rule to be applied (common vs personal, participants per item) and a clear next step/moment to clear."
        ),
        "evidence_strength": "Moderate qualitative",
        "key_evidence_ids": (
            "RE-2d57f8ba; RE-c70fe6a4; RE-c8442602; RE-de75a982; RE-5f718f49; RE-301a8cfd; RE-e11601e6; "
            "RE-9bda74f4; RE-87b8207a; RE-436321c6; RE-4cfa136c; RE-71f9d7eb; RE-e553e6f9; RE-9baddf34; RE-14ed0501; RE-1d1d4646"
        ),
        "linked_hypotheses": "H1",
    },
    {
        "q_id": "Q2",
        "question": "What happens between adding an expense and settling it?",
        "short_answer": (
            "Three overlapping clocks: logging lag (backlogs, “2 days after the trip”), the group's clearing cycle (weekly, month-end/salary, end-of-trip, quarterly leftovers), and follow-up lag. "
            "Clearing often happens through netting/simplify-debt, offsets or turn-taking rather than an app payment; the written record is treated as a nudging aid, not a guarantee."
        ),
        "evidence_strength": "Moderate qualitative",
        "key_evidence_ids": (
            "RE-2d57f8ba; RE-c70fe6a4; RE-73c140e3; RE-7511f73f; RE-d2b19234; RE-436321c6; RE-301a8cfd; RE-0c42687b; "
            "RE-89c47f9c; RE-850cbdfa; RE-e553e6f9; RE-71f9d7eb; RE-b08c07fc; RE-6af76f77; RE-2566f0d2; RE-378a8fce; "
            "RE-14ed0501; RE-df94465c; RE-81cf06d9"
        ),
        "linked_hypotheses": "H2, H3, H6",
    },
    {
        "q_id": "Q3",
        "question": "Why do some people settle in days and others in months?",
        "short_answer": (
            "Faster where a shared norm/habit exists, people see each other daily, there is a clear endpoint (trip/house week) or the tool is already open. "
            "Slower where payment is timed to salary (liquidity, not refusal), asking is avoided or resented, the record is missing/buried, or someone is free-riding. "
            "Stated reasons only; no rates."
        ),
        "evidence_strength": "Qualitative only — stated reasons and anecdotes, no rates",
        "key_evidence_ids": (
            "RE-d95bf294; RE-eaadd636; RE-2945fd36; RE-dfcf8992; RE-850cbdfa; RE-c444f791; RE-713ed2e7; RE-71f9d7eb; RE-b08c07fc; RE-abb407e9; "
            "RE-022da486; RE-7511f73f; RE-429c2385; RE-6f0920b5; RE-31e84c27; RE-4002f129; RE-9584df9e; RE-8c60e707; RE-2003955f; RE-2d57f8ba; "
            "RE-01f856ea; RE-0139fd63; RE-38c352a8; RE-7ac03bb5"
        ),
        "linked_hypotheses": "H3, H4, H5",
    },
    {
        "q_id": "Q4",
        "question": "How do people settle in practice (app / UPI / cash) and what happens afterwards?",
        "short_answer": (
            "UPI routes (GPay/PhonePe group split, direct UPI, UPI screenshots + remarks), cash pools/kitty and one-person pooling, and non-payment clearing: simplify-debt netting, turn-taking, "
            "cycles, rent/deposit offsets, repair add-ons and appliance buy-outs with depreciation. Afterwards: group-chat banter/norms, budget tracking, or relationship strain (stop paying first, stop going out, write-off, blocking)."
        ),
        "evidence_strength": "Moderate qualitative; no payment data collected or needed",
        "key_evidence_ids": (
            "RE-c9287196; RE-8b13ab93; RE-713ed2e7; RE-09baa0f7; RE-3fc6357b; RE-f1301e88; RE-378a8fce; RE-97866c35; RE-bc2bfea2; RE-9bda74f4; "
            "RE-89c47f9c; RE-2566f0d2; RE-1d1d4646; RE-e553e6f9; RE-81cf06d9; RE-b154817e; RE-b4c52bc7; RE-89449a7d; RE-b60e6717; "
            "RE-850cbdfa; RE-b365db60; RE-65b34bcb; RE-e11601e6; RE-7ee9491b; RE-a01a9041; RE-38c352a8; RE-0139fd63; RE-2d57f8ba"
        ),
        "linked_hypotheses": "H6",
    },
    {
        "q_id": "Q5",
        "question": "Who pays first and who settles last — and what is our own role in the evidence?",
        "short_answer": (
            "The narrators are mostly self-identified payers, trackers and chasers; roles can be shared or assigned (friends upload on someone's behalf, group leaders manage a 20-person trip), "
            "and the “always behind” person is described by others but rarely posts. No population answer is possible; public posts over-represent the payer role."
        ),
        "evidence_strength": "Qualitative; strong self-selection / role bias",
        "key_evidence_ids": (
            "RE-a0ccd2d9; RE-6f0920b5; RE-429c2385; RE-9584df9e; RE-301a8cfd; RE-87b8207a; RE-0c42687b; "
            "RE-e553e6f9; RE-5f718f49; RE-33f2ad4e; RE-69fd8996; RE-a6814c1c; RE-2d57f8ba; RE-0139fd63; RE-11534bc9"
        ),
        "linked_hypotheses": "H7, H8",
    },
    {
        "q_id": "Q6",
        "question": "What do people check, trust or doubt in balances?",
        "short_answer": (
            "They verify against source artefacts: pen-and-bill initials, retained/attached bills, UPI screenshots and remarks, spreadsheets. They doubt simplified-debt math and manual utility calculations. "
            "Trust breaks when pending items vanish or money moves unexpectedly (GPay groups disappearing; PhonePe split deductions not reaching the account); consent and exit controls matter."
        ),
        "evidence_strength": "Moderate qualitative",
        "key_evidence_ids": (
            "RE-87b8207a; RE-0c42687b; RE-378a8fce; RE-14ed0501; RE-37df56b6; RE-7511f73f; RE-a6814c1c; RE-9baddf34; "
            "RE-104d47f1; RE-87ed4253; RE-01f856ea; RE-3f4150d8; RE-d4d4b391; RE-9cbb1fa2; RE-9553a631; RE-1bcb66cc; RE-94bf7a2e; "
            "RE-d32d5814; RE-361dcd44; RE-49e05bd6; RE-0d6f29f6; RE-5765edb4; RE-71f9d7eb"
        ),
        "linked_hypotheses": "H9",
    },
    {
        "q_id": "Q7",
        "question": "What do people say outside the app about money owed?",
        "short_answer": (
            "Group chat (especially WhatsApp) is where balances are raised and norms negotiated. Direct asks can bring offence, delay, mockery, labels (“chindhi”, “miser”, “cheap”) and, for couples, stigma as transactional. "
            "Some groups normalise chasing or say “Clear my Splitwise”; Hinglish/Tamil code-mixing is the register."
        ),
        "evidence_strength": "Rich qualitative; conflict-skewed",
        "key_evidence_ids": (
            "RE-378a8fce; RE-b365db60; RE-65b34bcb; RE-850cbdfa; RE-a01a9041; RE-31e84c27; RE-6f0920b5; RE-4002f129; RE-0139fd63; "
            "RE-a5ecaf53; RE-69fd8996; RE-9584df9e; RE-5d321efe; RE-42a291fa; RE-11ab1a8a; RE-0df9add5; RE-a38796d2; "
            "RE-c8442602; RE-3f738ea1; RE-a6814c1c; RE-11534bc9; RE-33f2ad4e; RE-e553e6f9; RE-5dac2fee"
        ),
        "linked_hypotheses": "H10",
    },
    {
        "q_id": "Q8",
        "question": "Differences by group type, size and amounts",
        "short_answer": (
            "Group type changes the rule to agree and the clearing trigger: flatmates (common vs personal, fixed vs usage, guests, leavers, appliance buy-outs), friends/meals (small, frequent, awkward), "
            "trips (participant tracking, pools, end-of-trip), couples (pooled/ratio/alternating/vacations; debt frame rejected), office/family (thin evidence). "
            "Size amplifies coordination (one unwilling member can block a large group); amounts show no monotonic effect — ₹500 is chased for a year, ₹25k is written off."
        ),
        "evidence_strength": "Moderate for flatmates/friends/trips/couples; thin for office/family; anecdotal for size and amounts",
        "key_evidence_ids": (
            "RE-9bda74f4; RE-87b8207a; RE-702dbb3a; RE-09aa8340; RE-89449a7d; RE-b4c52bc7; RE-b60e6717; RE-a01a9041; "
            "RE-850cbdfa; RE-71f9d7eb; RE-5765edb4; RE-9baddf34; RE-429c2385; RE-a0ccd2d9; RE-69fd8996; RE-1d1d4646; RE-e553e6f9; "
            "RE-436321c6; RE-97866c35; RE-bc2bfea2; RE-b08c07fc; RE-abb407e9; RE-a6814c1c; RE-73c140e3; RE-64ab3c11; RE-0c42687b; RE-14ed0501; "
            "RE-42a291fa; RE-11ab1a8a; RE-0df9add5; RE-a38796d2; RE-be903164; RE-b381c6e2; RE-4987ea3e; RE-172fa6a6; RE-efa7ffba; RE-290c1c24; RE-df94465c; "
            "RE-8bb6feda; RE-d2e0d555; RE-9584df9e; RE-0139fd63; RE-38c352a8; RE-7ac03bb5; RE-9cee00c8"
        ),
        "linked_hypotheses": "H11",
    },
    {
        "q_id": "Q9",
        "question": "Consistent unmet needs",
        "short_answer": (
            "Most consistent across group types: (1) fair, explicit sharing rules; (2) visibility/findability of pending balances; (3) trustworthy, auditable balances; "
            "(4) a way to clear without a personal awkward ask; (5) unlimited low-friction logging. Asked for but out of scope: reminder/request buttons and in-app UPI settlement. "
            "Also: non-debt couple/household tracking; plain language and code-mixed copy."
        ),
        "evidence_strength": "Qualitative synthesis — ranking reflects recurrence in a purposeful sample, not frequency",
        "key_evidence_ids": (
            "RE-9bda74f4; RE-702dbb3a; RE-09aa8340; RE-436321c6; RE-4cfa136c; RE-88ef63d9; RE-3d858d22; RE-104d47f1; RE-87ed4253; RE-01f856ea; RE-3f4150d8; RE-d4d4b391; "
            "RE-87b8207a; RE-0c42687b; RE-37df56b6; RE-429c2385; RE-31e84c27; RE-a5ecaf53; RE-69fd8996; RE-c8442602; RE-de75a982; "
            "RE-0442d737; RE-34c66e3a; RE-02b5d55c; RE-92440a95; RE-b5ac1a9b; RE-3ac908ac; RE-53f2535b; RE-53163f15; RE-65b34bcb; RE-df94465c; RE-e11601e6; RE-a6814c1c; RE-9baddf34"
        ),
        "linked_hypotheses": "H11, H12",
    },
]


# ---------------------------------------------------------------------------
# Table definitions: different source families -> different columns
# ---------------------------------------------------------------------------

def all_evidence_row(e: dict) -> dict:
    return {
        "id": e.get("id"),
        "source_id": e.get("source_id"),
        "source_type": e.get("source_type"),
        "family": e.get("family"),
        "evidence_tier": e.get("evidence_tier"),
        "relevance": e.get("relevance"),
        "product_scope": e.get("product_scope"),
        "products_mentioned": as_text(e.get("products_mentioned")),
        "published_date": e.get("published_date"),
        "published_relative": e.get("published_relative"),
        "excerpt": e.get("excerpt"),
        "url": e.get("url"),
        "author_key": e.get("author_key"),
        "independent_experience": as_text(e.get("independent_experience")),
        "redacted": as_text(e.get("redacted")),
        "store": e.get("store"),
        "rating": e.get("rating"),
        "review_title": e.get("review_title"),
        "app_version": e.get("app_version"),
        "subreddit": e.get("subreddit"),
        "thread_title": e.get("thread_title"),
        "is_post": as_text(e.get("is_post")),
        "depth": e.get("depth"),
        "helpful_count": e.get("helpful_count"),
        "video_id": e.get("video_id"),
        "video_title": e.get("video_title"),
        "article_platform": e.get("article_platform"),
        "article_title": e.get("article_title"),
        "external_id": e.get("external_id"),
        "discussion_id": e.get("discussion_id"),
    }


ALL_COLS = [
    ("id", "Stable content-hash evidence ID (RE-xxxxxxxx)"),
    ("source_id", "RS source ledger ID"),
    ("source_type", "app_store_review / forum_thread / forum_comment / youtube_comment / news_article / product_blog"),
    ("family", "Coarse family: app_store_review / reddit / youtube_comment / article"),
    ("evidence_tier", "first_hand_public or secondary_source"),
    ("relevance", "core or adjacent (keyword screen; not a verified topic label)"),
    ("product_scope", "Product(s) named in the item: splitwise / gpay / phonepe / multi_product / product_agnostic"),
    ("products_mentioned", "Product names detected in the text (semicolon-separated)"),
    ("published_date", "Publication date (UTC date for app reviews; post/paragraph date otherwise; blank for YouTube)"),
    ("published_relative", "YouTube relative date label (e.g. “2 years ago”)"),
    ("excerpt", "Verbatim text after PII redaction"),
    ("url", "Public URL of the review / comment / thread / paragraph"),
    ("author_key", "Irreversible hash of author handle (blank where not applicable)"),
    ("independent_experience", "Mechanical flag: true when one item = one author (not a verification of independence)"),
    ("redacted", "true if regex PII redaction changed the text"),
    ("store", "App review store: Google Play (India) or Apple App Store (India)"),
    ("rating", "App review star rating 1–5"),
    ("review_title", "App review headline (where present)"),
    ("app_version", "App version (where exposed)"),
    ("subreddit", "Reddit subreddit name"),
    ("thread_title", "Reddit thread title (for posts and comments)"),
    ("is_post", "true for Reddit original post, false for comment"),
    ("depth", "Reddit comment nesting depth (0 = top-level)"),
    ("helpful_count", "Reddit score / YouTube likes / Apple helpful votes where exposed (may be blank)"),
    ("video_id", "YouTube video id"),
    ("video_title", "YouTube video title"),
    ("article_platform", "Article/blog platform name"),
    ("article_title", "Article/blog title"),
    ("external_id", "Native id: review id, Reddit thing id, YouTube comment id, or paragraph order (para-01…)"),
    ("discussion_id", "Grouping key: thread / video / article / review container"),
]


def reviews_rows(ev):
    cols = [
        ("id", "Evidence ID"), ("source_id", "Source ID"), ("store", "Store"), ("product_scope", "Product"),
        ("published_date", "Date"), ("rating", "Rating"), ("review_title", "Review title"),
        ("excerpt", "Review text (verbatim after PII redaction)"), ("relevance", "Relevance: core / adjacent"),
        ("helpful_count", "Helpful votes (where exposed)"), ("app_version", "App version (where exposed)"),
        ("url", "Public URL"),
    ]
    rows = []
    for e in ev:
        if e["source_type"] == "app_store_review":
            rows.append({
                "id": e["id"], "source_id": e["source_id"], "store": e.get("store", ""), "product_scope": e.get("product_scope", ""),
                "published_date": e.get("published_date", ""), "rating": e.get("rating", ""), "review_title": e.get("review_title", ""),
                "excerpt": e.get("excerpt", ""), "relevance": e.get("relevance", ""), "helpful_count": e.get("helpful_count", ""),
                "app_version": e.get("app_version", ""), "url": e.get("url", ""),
            })
    return cols, rows


def reddit_post_rows(ev):
    cols = [
        ("id", "Evidence ID"), ("source_id", "Source ID"), ("subreddit", "Subreddit"), ("published_date", "Post date"),
        ("thread_title", "Thread title"), ("excerpt", "Post body (verbatim after PII redaction)"), ("relevance", "Relevance"),
        ("product_scope", "Product scope"), ("products_mentioned", "Products mentioned"), ("author_key", "Hashed author"),
        ("helpful_count", "Reddit score (where exposed)"), ("url", "Public URL"),
    ]
    rows = []
    for e in ev:
        if e["source_type"] == "forum_thread":
            rows.append({
                "id": e["id"], "source_id": e["source_id"], "subreddit": e.get("subreddit", ""), "published_date": e.get("published_date", ""),
                "thread_title": e.get("thread_title") or e.get("title", ""), "excerpt": e.get("excerpt", ""), "relevance": e.get("relevance", ""),
                "product_scope": e.get("product_scope", ""), "products_mentioned": as_text(e.get("products_mentioned")),
                "author_key": e.get("author_key", ""), "helpful_count": e.get("helpful_count", ""), "url": e.get("url", ""),
            })
    return cols, rows


def reddit_comment_rows(ev):
    cols = [
        ("id", "Evidence ID"), ("source_id", "Source ID"), ("subreddit", "Subreddit"), ("published_date", "Comment date"),
        ("thread_title", "Thread title"), ("depth", "Nesting depth (0 = top-level)"), ("excerpt", "Comment text (verbatim after PII redaction)"),
        ("helpful_count", "Reddit score (where exposed)"), ("relevance", "Relevance"), ("product_scope", "Product scope"),
        ("products_mentioned", "Products mentioned"), ("author_key", "Hashed author"), ("url", "Public URL"),
    ]
    rows = []
    for e in ev:
        if e["source_type"] == "forum_comment":
            rows.append({
                "id": e["id"], "source_id": e["source_id"], "subreddit": e.get("subreddit", ""), "published_date": e.get("published_date", ""),
                "thread_title": e.get("thread_title", ""), "depth": e.get("depth", ""), "excerpt": e.get("excerpt", ""),
                "helpful_count": e.get("helpful_count", ""), "relevance": e.get("relevance", ""), "product_scope": e.get("product_scope", ""),
                "products_mentioned": as_text(e.get("products_mentioned")), "author_key": e.get("author_key", ""), "url": e.get("url", ""),
            })
    return cols, rows


def youtube_rows(ev):
    cols = [
        ("id", "Evidence ID"), ("source_id", "Source ID"), ("video_id", "YouTube video id"), ("video_title", "Video title"),
        ("published_relative", "Relative date label as shown by YouTube"), ("excerpt", "Comment text (verbatim after PII redaction)"),
        ("helpful_count", "Likes (where exposed)"), ("relevance", "Relevance"), ("product_scope", "Product scope"),
        ("products_mentioned", "Products mentioned"), ("author_key", "Hashed author"), ("url", "Public comment URL"),
    ]
    rows = []
    for e in ev:
        if e["source_type"] == "youtube_comment":
            rows.append({
                "id": e["id"], "source_id": e["source_id"], "video_id": e.get("video_id", ""), "video_title": e.get("video_title", ""),
                "published_relative": e.get("published_relative", ""), "excerpt": e.get("excerpt", ""), "helpful_count": e.get("helpful_count", ""),
                "relevance": e.get("relevance", ""), "product_scope": e.get("product_scope", ""),
                "products_mentioned": as_text(e.get("products_mentioned")), "author_key": e.get("author_key", ""), "url": e.get("url", ""),
            })
    return cols, rows


def article_rows(ev):
    cols = [
        ("id", "Evidence ID"), ("source_id", "Source ID"), ("article_platform", "Platform / publication"),
        ("article_title", "Article or blog title"), ("published_date", "Publication date"), ("source_type", "news_article or product_blog"),
        ("evidence_tier", "Always secondary_source"), ("para_order", "Paragraph order in the source (para-01 = first kept)"),
        ("excerpt", "Paragraph text (verbatim; boilerplate may remain)"), ("relevance", "Relevance"),
        ("product_scope", "Product scope"), ("products_mentioned", "Products mentioned"), ("url", "Public URL"),
    ]
    rows = []
    for e in ev:
        if e["source_type"] in ("news_article", "product_blog"):
            rows.append({
                "id": e["id"], "source_id": e["source_id"], "article_platform": e.get("article_platform", ""),
                "article_title": e.get("article_title") or e.get("title", ""), "published_date": e.get("published_date", ""),
                "source_type": e.get("source_type", ""), "evidence_tier": e.get("evidence_tier", ""),
                "para_order": e.get("external_id", ""), "excerpt": e.get("excerpt", ""), "relevance": e.get("relevance", ""),
                "product_scope": e.get("product_scope", ""), "products_mentioned": as_text(e.get("products_mentioned")),
                "url": e.get("url", ""),
            })
    return cols, rows


def source_rows(sources, ev, manifest):
    raw = manifest.get("raw_by_source_key", {})
    by_src = {}
    for e in ev:
        by_src.setdefault(e["source_id"], []).append(e)
    cols = [
        ("id", "Source ID (RSxxx)"), ("source_key", "Collector key"), ("source_type", "app_store_review / forum_thread / youtube_video_comments / news_article / product_blog"),
        ("platform", "Platform / publication"), ("title", "Source title (thread / video / article / feed)"), ("published_date", "Publication date (blank where not applicable)"),
        ("country_scope", "India / other flag from the source ledger"), ("collected_at", "Collection date"),
        ("raw_items_fetched", "Raw items fetched/captured before screening and de-duplication"),
        ("included_items", "Evidence items retained in the corpus"), ("core_items", "Retained items screened as core"),
        ("adjacent_items", "Retained items screened as adjacent (Splitwise logging/monetisation only)"),
        ("secondary_items", "Retained items with evidence_tier=secondary_source"), ("url", "Public source URL (thread, video, article listing, or review feed)"),
        ("notes", "Collection / content notes from the source ledger"),
    ]
    rows = []
    for s in sources:
        items = by_src.get(s["id"], [])
        rel = Counter(e.get("relevance") for e in items)
        rows.append({
            "id": s["id"], "source_key": s.get("source_key", ""), "source_type": s.get("source_type", ""),
            "platform": s.get("platform", ""), "title": s.get("title", ""), "published_date": s.get("published_date", ""),
            "country_scope": s.get("country_scope", ""), "collected_at": s.get("collected_at", ""),
            "raw_items_fetched": raw.get(s.get("source_key", ""), 0), "included_items": len(items),
            "core_items": rel.get("core", 0), "adjacent_items": rel.get("adjacent", 0),
            "secondary_items": sum(1 for e in items if e.get("evidence_tier") == "secondary_source"),
            "url": s.get("url", ""), "notes": s.get("notes", ""),
        })
    return cols, rows


# ---------------------------------------------------------------------------
# XLSX writer
# ---------------------------------------------------------------------------

HEADER_FILL = "1F3864"
HEADER_FONT = "FFFFFF"
ALT_FILL = "F2F5FA"


def write_xlsx(path: Path, sheets: list[tuple[str, list[tuple[str, str]], list[dict], dict]]) -> None:
    """Write a formatted workbook. sheets = [(name, [(col_key, col_desc)...], rows, options)]."""
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    from openpyxl.utils import get_column_letter

    wb = Workbook()
    wb.remove(wb.active)

    header_font = Font(bold=True, color=HEADER_FONT, size=11)
    header_fill = PatternFill("solid", fgColor=HEADER_FILL)
    alt_fill = PatternFill("solid", fgColor=ALT_FILL)
    thin = Side(style="thin", color="D0D7E2")
    border = Border(bottom=thin)
    wrap_top = Alignment(wrap_text=True, vertical="top")
    top = Alignment(vertical="top")

    for name, cols, rows, opts in sheets:
        ws = wb.create_sheet(title=name)
        keys = [k for k, _ in cols]
        headers = keys  # same column names as the CSVs; human descriptions live in the Schema sheet
        ws.append(headers)
        for c in range(1, len(headers) + 1):
            cell = ws.cell(row=1, column=c)
            cell.font = header_font
            cell.fill = header_fill
            cell.alignment = Alignment(wrap_text=True, vertical="center")
            cell.border = border
        ws.row_dimensions[1].height = 32

        numeric = opts.get("numeric", set())
        wrap = opts.get("wrap", set())
        for r_idx, row in enumerate(rows, start=2):
            values = [xlsx_value(row.get(k, ""), k in numeric) for k in keys]
            for c_idx, val in enumerate(values, start=1):
                cell = ws.cell(row=r_idx, column=c_idx)
                cell.value = None if val == "" else val
                if isinstance(val, str) and val.startswith("="):
                    cell.data_type = "s"  # never let text become a formula
                cell.alignment = wrap_top if keys[c_idx - 1] in wrap else top
                if r_idx % 2 == 0:
                    cell.fill = alt_fill

        widths = opts.get("widths", {})
        for i, k in enumerate(keys, start=1):
            ws.column_dimensions[get_column_letter(i)].width = widths.get(k, max(12, min(42, len(headers[i - 1]) + 4)))
        ws.freeze_panes = "A2"
        if rows:
            ws.auto_filter.ref = f"A1:{get_column_letter(len(headers))}{len(rows) + 1}"
        ws.sheet_view.showGridLines = opts.get("gridlines", True)
        ws.sheet_properties.tabColor = opts.get("tab_color", "1F3864")

    # Schema: one row per (sheet, column) with a plain-language description
    schema = wb.create_sheet(title="Schema")
    schema.append(["sheet", "column", "description"])
    for c in range(1, 4):
        cell = schema.cell(row=1, column=c)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = Alignment(wrap_text=True, vertical="center")
        cell.border = border
    schema.row_dimensions[1].height = 24
    s_row = 2
    for name, cols, _rows, _opts in sheets:
        for key, desc in cols:
            schema.cell(row=s_row, column=1, value=name)
            schema.cell(row=s_row, column=2, value=key)
            schema.cell(row=s_row, column=3, value=xml_safe(desc))
            for c in range(1, 4):
                schema.cell(row=s_row, column=c).alignment = wrap_top
                if s_row % 2 == 0:
                    schema.cell(row=s_row, column=c).fill = alt_fill
            s_row += 1
    for col_letter, width in (("A", 20), ("B", 24), ("C", 90)):
        schema.column_dimensions[col_letter].width = width
    schema.freeze_panes = "A2"
    schema.auto_filter.ref = f"A1:C{s_row - 1}"
    schema.sheet_properties.tabColor = "7F7F7F"

    # README first, Schema second
    readme = wb.create_sheet(title="README", index=0)
    wb.move_sheet("Schema", offset=1 - wb.sheetnames.index("Schema"))
    readme.column_dimensions["A"].width = 34
    readme.column_dimensions["B"].width = 130
    readme.sheet_view.showGridLines = False
    for r_idx, (label, value) in enumerate(README_ROWS, start=1):
        a = readme.cell(row=r_idx, column=1, value=xml_safe(label))
        b = readme.cell(row=r_idx, column=2, value=xml_safe(value))
        a.font = Font(bold=True, color="1F3864" if r_idx == 1 else "000000", size=14 if r_idx == 1 else 11)
        a.alignment = Alignment(wrap_text=True, vertical="top")
        b.alignment = Alignment(wrap_text=True, vertical="top")
        if label in ("Sheet", "Item"):
            a.font = Font(bold=True, color=HEADER_FONT)
            b.font = Font(bold=True, color=HEADER_FONT)
            a.fill = PatternFill("solid", fgColor=HEADER_FILL)
            b.fill = PatternFill("solid", fgColor=HEADER_FILL)
    wb.save(path)


# ---------------------------------------------------------------------------
# Markdown doc writer
# ---------------------------------------------------------------------------

FAMILY_META = [
    ("App Reviews", "02_app_reviews.csv", "app_store_review"),
    ("Reddit Posts", "03_reddit_posts.csv", "forum_thread"),
    ("Reddit Comments", "04_reddit_comments.csv", "forum_comment"),
    ("YouTube Comments", "05_youtube_comments.csv", "youtube_comment"),
    ("Articles", "06_articles.csv", "news_article+product_blog"),
    ("Sources", "00_sources.csv", "sources"),
    ("All Evidence (master)", "01_all_evidence.csv", "all"),
]


def build_readme_rows(stats: dict, sheet_guide: list[tuple[str, str, str]]) -> list[tuple[str, str]]:
    rows = [
        ("India shared-expense research — tabular dataset", ""),
        ("", ""),
        ("What this is", "Research tables for the public-evidence corpus on shared expenses in India (Splitwise, Google Pay, PhonePe). "
                         "One sheet per source family because each family has different meaningful columns, plus a union 'All Evidence' sheet and synthesis sheets."),
        ("Built", f"{stats['today']} (from data/research_corpus.json built {stats['built_at']})"),
        ("Evidence items", str(stats["total_evidence"])),
        ("Sources", f"{stats['total_sources']} in ledger; {stats['contributing_sources']} contributing ≥1 item"),
        ("Raw items fetched/captured", str(stats["raw_total"])),
        ("Date range (dated items)", f"{stats['date_min']} → {stats['date_max']} (YouTube comments carry relative labels only)"),
        ("First-hand / secondary", f"{stats['first_hand']} / {stats['secondary']}"),
        ("Relevance", f"core {stats['core']} / adjacent {stats['adjacent']} (keyword screen, not hand-verified per item)"),
        ("", ""),
        ("Sheet", "Contents"),
    ]
    for name, rows_count, desc in sheet_guide:
        rows.append((name, desc if rows_count == "—" else f"{rows_count} rows — {desc}"))
    rows += [
        ("", ""),
        ("Reading rules", "1) Convenience/purposeful sample of public posts, reviews and articles — not representative; no incidence, settlement rates, market share or causal claims."),
        ("", "2) Complaint/self-selection bias: Splitwise reviews are 49.4% 1★; Reddit threads were found by searching for problems; silent settlements and non-posters are absent."),
        ("", "3) Every item is public text after regex PII redaction; author handles are irreversibly hashed; no UPI IDs, bank details, screenshots, phone numbers or group-member names were collected."),
        ("", "4) 'adjacent' = Splitwise app reviews on logging/monetisation/feature friction only; do not use them as settlement evidence."),
        ("", "5) Articles/blogs (140 items) are secondary_source; the 12 product/competitor blogs are commercially interested and their claims are unverified."),
        ("", "6) RS068 (r/Travel_Hack, USD) and RS023 (YouTube couples video, US salaries) are not clearly India-specific and are excluded from India-specific claims where cited."),
        ("", "7) App-review raw counts (Sources sheet) count both sorts before de-duplication, so raw > included; Play/Apple feeds are recent/helpful windows, not full history."),
        ("", "8) RS057 (r/delhi) and RS071 (r/UPI) contributed 0 included items and therefore appear in Sources but not in the evidence tables."),
        ("", "9) Evidence IDs are content-derived hashes (RE-xxxxxxxx) and are stable across rebuilds; source IDs (RSxxx) are fixed in the ledger."),
        ("", ""),
        ("How to regenerate", "py scripts/research_tables.py  (reads data/research_corpus.json + data/research_manifest.json; writes data/research_tables/*.csv, data/research_tables.xlsx and docs/RESEARCH_TABLES.md)"),
    ]
    return rows


# ---------------------------------------------------------------------------

README_ROWS: list[tuple[str, str]] = []


def main() -> None:
    corpus = json.loads(CORPUS.read_text(encoding="utf-8"))
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    ev = corpus["evidence"]
    sources = corpus["sources"]
    raw_total = int(manifest.get("raw_fetched_items") or 0)

    stats = {
        "today": date.today().isoformat(),
        "built_at": corpus.get("metadata", {}).get("built_at", ""),
        "total_evidence": len(ev),
        "total_sources": len(sources),
        "contributing_sources": len({e["source_id"] for e in ev}),
        "raw_total": raw_total,
        "date_min": corpus.get("metadata", {}).get("date_range_included", {}).get("min", "")
        or manifest.get("date_range_included", {}).get("min", ""),
        "date_max": corpus.get("metadata", {}).get("date_range_included", {}).get("max", "")
        or manifest.get("date_range_included", {}).get("max", ""),
        "first_hand": sum(1 for e in ev if e.get("evidence_tier") == "first_hand_public"),
        "secondary": sum(1 for e in ev if e.get("evidence_tier") == "secondary_source"),
        "core": sum(1 for e in ev if e.get("relevance") == "core"),
        "adjacent": sum(1 for e in ev if e.get("relevance") == "adjacent"),
    }
    if not stats["date_min"]:
        dates = sorted(e["published_date"] for e in ev if e.get("published_date"))
        stats["date_min"], stats["date_max"] = dates[0], dates[-1]

    # ---- validate synthesis IDs before writing
    known = {e["id"] for e in ev}
    id_re = re.compile(r"RE-[0-9a-f]{8}(?:-\d+)?")
    bad = []
    for row in KEY_FINDINGS:
        for v in row.values():
            bad += [i for i in id_re.findall(str(v)) if i not in known]
    for row in QUESTIONS:
        for v in row.values():
            bad += [i for i in id_re.findall(str(v)) if i not in known]
    if bad:
        raise SystemExit(f"Unresolved evidence IDs in synthesis tables: {sorted(set(bad))}")

    # ---- build tables
    review_cols, reviews = reviews_rows(ev)
    post_cols, posts = reddit_post_rows(ev)
    comment_cols, comments = reddit_comment_rows(ev)
    yt_cols, yt = youtube_rows(ev)
    art_cols, articles = article_rows(ev)
    src_cols, src_rows_data = source_rows(sources, ev, manifest)
    all_rows = [all_evidence_row(e) for e in ev]
    all_cols = [(k, desc) for k, desc in ALL_COLS]

    kf_cols = [
        ("finding_id", "Finding ID (KF1–KF8)"),
        ("finding", "Key finding title (states the message)"),
        ("direct_evidence", "Verbatim quotes and observations with [RE-…] evidence IDs"),
        ("ai_interpretation", "Analyst interpretation — labelled as AI interpretation, not a source claim"),
        ("counter_evidence_or_limit", "Counter-evidence, exceptions and limits"),
        ("linked_hypotheses", "Primary-research hypotheses linked to this finding"),
    ]
    q_cols = [
        ("q_id", "Part 1 question ID (Q1–Q9)"),
        ("question", "Part 1 research question"),
        ("short_answer", "Short answer synthesised from the corpus"),
        ("evidence_strength", "Strength of evidence in this corpus"),
        ("key_evidence_ids", "Key supporting evidence IDs (resolve in corpus)"),
        ("linked_hypotheses", "Primary-research hypotheses linked to this question"),
    ]

    # ---- CSVs
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    csv_write(OUT_DIR / "00_sources.csv", [k for k, _ in src_cols], src_rows_data)
    csv_write(OUT_DIR / "01_all_evidence.csv", [k for k, _ in all_cols], all_rows)
    csv_write(OUT_DIR / "02_app_reviews.csv", [k for k, _ in review_cols], reviews)
    csv_write(OUT_DIR / "03_reddit_posts.csv", [k for k, _ in post_cols], posts)
    csv_write(OUT_DIR / "04_reddit_comments.csv", [k for k, _ in comment_cols], comments)
    csv_write(OUT_DIR / "05_youtube_comments.csv", [k for k, _ in yt_cols], yt)
    csv_write(OUT_DIR / "06_articles.csv", [k for k, _ in art_cols], articles)
    csv_write(OUT_DIR / "07_key_findings.csv", [k for k, _ in kf_cols], KEY_FINDINGS)
    csv_write(OUT_DIR / "08_part1_questions.csv", [k for k, _ in q_cols], QUESTIONS)

    # ---- README + workbook
    schema_rows = sum(len(c) for c in (src_cols, all_cols, review_cols, post_cols, comment_cols, yt_cols, art_cols, kf_cols, q_cols))
    sheet_guide = [
        ("README", "—", "This guide."),
        ("Schema", f"{schema_rows}", "Column dictionary: one row per (sheet, column) with a plain-language description. Column headers in the data sheets match the CSV column names."),
        ("Sources", f"{len(src_rows_data)}", "Source ledger with raw vs included counts, platform, URL, notes."),
        ("All Evidence", f"{len(all_rows)}", "Union table of all evidence items with every field."),
        ("App Reviews", f"{len(reviews)}", "India app-store reviews for Splitwise, Google Pay and PhonePe."),
        ("Reddit Posts", f"{len(posts)}", "Original posts of the 31 contributing Reddit threads."),
        ("Reddit Comments", f"{len(comments)}", "Captured comments of the same threads."),
        ("YouTube Comments", f"{len(yt)}", "Top-level comments on selected videos (relative dates only)."),
        ("Articles", f"{len(articles)}", "News and product/competitor blog paragraphs (secondary source)."),
        ("Key Findings", f"{len(KEY_FINDINGS)}", "KF1–KF8 with evidence, interpretation, counter-evidence and hypotheses (from RESEARCH_FINDINGS_INITIAL.md)."),
        ("Part 1 Questions", f"{len(QUESTIONS)}", "Q1–Q9 short answers, evidence strength, key IDs and hypotheses."),
    ]
    global README_ROWS
    README_ROWS = build_readme_rows(stats, sheet_guide)

    sheets = [
        ("Sources", src_cols, src_rows_data, {
            "wrap": {"title", "url", "notes", "platform"},
            "numeric": {"raw_items_fetched", "included_items", "core_items", "adjacent_items", "secondary_items"},
            "widths": {"id": 8, "source_key": 22, "source_type": 22, "platform": 32, "title": 46, "published_date": 13,
                       "country_scope": 12, "collected_at": 12, "raw_items_fetched": 12, "included_items": 10,
                       "core_items": 9, "adjacent_items": 10, "secondary_items": 11, "url": 46, "notes": 60},
        }),
        ("All Evidence", all_cols, all_rows, {
            "wrap": {"excerpt", "url", "review_title", "thread_title", "video_title", "article_title", "article_platform"},
            "numeric": {"rating", "depth", "helpful_count"},
            "widths": {"id": 13, "source_id": 8, "source_type": 16, "family": 15, "evidence_tier": 16, "relevance": 10,
                       "product_scope": 15, "products_mentioned": 18, "published_date": 12, "published_relative": 14,
                       "excerpt": 80, "url": 40, "author_key": 18, "independent_experience": 12, "redacted": 9,
                       "store": 22, "rating": 7, "review_title": 26, "app_version": 12, "subreddit": 16, "thread_title": 36,
                       "is_post": 8, "depth": 7, "helpful_count": 10, "video_id": 14, "video_title": 36, "article_platform": 20,
                       "article_title": 36, "external_id": 16, "discussion_id": 22},
        }),
        ("App Reviews", review_cols, reviews, {
            "wrap": {"excerpt", "review_title", "url"},
            "numeric": {"rating", "helpful_count"},
            "widths": {"id": 13, "source_id": 8, "store": 22, "product_scope": 11, "published_date": 12, "rating": 7,
                       "review_title": 30, "excerpt": 90, "relevance": 10, "helpful_count": 11, "app_version": 12, "url": 42},
        }),
        ("Reddit Posts", post_cols, posts, {
            "wrap": {"excerpt", "thread_title", "url"},
            "numeric": {"helpful_count"},
            "widths": {"id": 13, "source_id": 8, "subreddit": 18, "published_date": 12, "thread_title": 42, "excerpt": 95,
                       "relevance": 10, "product_scope": 15, "products_mentioned": 18, "author_key": 18, "helpful_count": 10, "url": 46},
        }),
        ("Reddit Comments", comment_cols, comments, {
            "wrap": {"excerpt", "thread_title", "url"},
            "numeric": {"depth", "helpful_count"},
            "widths": {"id": 13, "source_id": 8, "subreddit": 18, "published_date": 12, "thread_title": 38, "depth": 8,
                       "excerpt": 95, "helpful_count": 10, "relevance": 10, "product_scope": 15, "products_mentioned": 18,
                       "author_key": 18, "url": 46},
        }),
        ("YouTube Comments", yt_cols, yt, {
            "wrap": {"excerpt", "video_title", "url"},
            "numeric": {"helpful_count"},
            "widths": {"id": 13, "source_id": 8, "video_id": 14, "video_title": 46, "published_relative": 15, "excerpt": 85,
                       "helpful_count": 10, "relevance": 10, "product_scope": 15, "products_mentioned": 18, "author_key": 18, "url": 46},
        }),
        ("Articles", art_cols, articles, {
            "wrap": {"excerpt", "article_title", "article_platform", "url"},
            "widths": {"id": 13, "source_id": 8, "article_platform": 22, "article_title": 42, "published_date": 12,
                       "source_type": 15, "evidence_tier": 16, "para_order": 10, "excerpt": 100, "relevance": 10,
                       "product_scope": 15, "products_mentioned": 18, "url": 46},
        }),
        ("Key Findings", kf_cols, KEY_FINDINGS, {
            "wrap": {"finding", "direct_evidence", "ai_interpretation", "counter_evidence_or_limit", "linked_hypotheses"},
            "widths": {"finding_id": 8, "finding": 36, "direct_evidence": 80, "ai_interpretation": 60, "counter_evidence_or_limit": 55, "linked_hypotheses": 16},
            "tab_color": "2E7D32",
        }),
        ("Part 1 Questions", q_cols, QUESTIONS, {
            "wrap": {"question", "short_answer", "evidence_strength", "key_evidence_ids", "linked_hypotheses"},
            "widths": {"q_id": 6, "question": 40, "short_answer": 80, "evidence_strength": 32, "key_evidence_ids": 60, "linked_hypotheses": 14},
            "tab_color": "2E7D32",
        }),
    ]
    try:
        write_xlsx(OUT_XLSX, sheets)
        xlsx_status = f"wrote {OUT_XLSX.relative_to(ROOT)} ({OUT_XLSX.stat().st_size:,} bytes, {len(sheets) + 1} sheets)"
    except ImportError:
        xlsx_status = "openpyxl not installed — XLSX skipped (CSV tables and markdown still written)"

    # ---- Markdown doc
    md: list[str] = []
    md.append("# Research Tables — Tabular Formats for the Shared-Expense Evidence Corpus")
    md.append("")
    md.append(f"**Generated:** {stats['today']} from `data/research_corpus.json` (built {stats['built_at']}; "
              f"**{stats['total_evidence']:,} evidence items / {stats['total_sources']} sources / {stats['raw_total']:,} raw items fetched**). "
              "Source data and methodology: [`RESEARCH_DATA.md`](RESEARCH_DATA.md); findings narrative: [`RESEARCH_FINDINGS_INITIAL.md`](RESEARCH_FINDINGS_INITIAL.md).")
    md.append("")
    md.append("The evidence mixes four source families that do **not** share a schema, so each family has its own table with only its meaningful columns, "
              "plus a union master table for filtering. The same tables are available as:")
    md.append("")
    md.append("| File | Contents |")
    md.append("|---|---|")
    md.append("| `data/research_tables.xlsx` | One workbook: `README`, `Schema` (column dictionary), `Sources`, `All Evidence`, `App Reviews`, `Reddit Posts`, `Reddit Comments`, `YouTube Comments`, `Articles`, `Key Findings`, `Part 1 Questions`. Column headers match the CSV column names; numeric columns (ratings, scores/likes, depths, source counts) are stored as real numbers. |")
    md.append("| `data/research_tables/*.csv` | The same tables as UTF-8-BOM CSVs (open directly in Excel / Sheets) |")
    md.append("| `docs/RESEARCH_TABLES.md` | This document — schemas, counts, samples and the two synthesis tables |")
    md.append("")
    md.append("Regenerate with `py scripts/research_tables.py` (reads the cached corpus; no network).")
    md.append("")
    md.append("> **Read first.** Convenience sample of public posts, reviews and articles — not representative; no settlement rates, market shares or causal claims. "
              "`adjacent` Splitwise reviews are logging/monetisation friction only. Articles/blogs are secondary sources. RS068 and RS023 are not clearly India-specific and are excluded from India-specific claims. "
              "See `RESEARCH_DATA.md` §7 for the full bias register.")
    md.append("")
    md.append("## 1. Tables at a glance")
    md.append("")
    md.append("| Sheet / CSV | Rows | One row = | Distinct columns |")
    md.append("|---|---:|---|---|")
    md.append(f"| `Sources` (`00_sources.csv`) | {len(src_rows_data)} | one public source (app feed, Reddit thread, YouTube video, article) | 15 |")
    md.append(f"| `All Evidence` (`01_all_evidence.csv`) | {len(all_rows)} | one evidence item, union of all fields | {len(all_cols)} |")
    md.append(f"| `App Reviews` (`02_app_reviews.csv`) | {len(reviews)} | one India app-store review | {len(review_cols)} |")
    md.append(f"| `Reddit Posts` (`03_reddit_posts.csv`) | {len(posts)} | one Reddit original post | {len(post_cols)} |")
    md.append(f"| `Reddit Comments` (`04_reddit_comments.csv`) | {len(comments)} | one captured Reddit comment | {len(comment_cols)} |")
    md.append(f"| `YouTube Comments` (`05_youtube_comments.csv`) | {len(yt)} | one top-level YouTube comment | {len(yt_cols)} |")
    md.append(f"| `Articles` (`06_articles.csv`) | {len(articles)} | one kept paragraph from a news article or product blog | {len(art_cols)} |")
    md.append(f"| `Key Findings` (`07_key_findings.csv`) | {len(KEY_FINDINGS)} | one key finding (KF1–KF8) with evidence, interpretation, counter-evidence | {len(kf_cols)} |")
    md.append(f"| `Part 1 Questions` (`08_part1_questions.csv`) | {len(QUESTIONS)} | one Part 1 question (Q1–Q9) with short answer, strength and key IDs | {len(q_cols)} |")
    md.append("")
    md.append("## 2. What is different about each table (and why)")
    md.append("")
    md.append("- **App Reviews** carry `store`, `rating`, `review_title`, `app_version`, `helpful_count` — none of which exist for Reddit, YouTube or articles.")
    md.append("- **Reddit Posts / Comments** carry `subreddit`, `thread_title`, `depth` (comments only), Reddit `helpful_count` (score) and `author_key`; they have no rating or store.")
    md.append("- **YouTube Comments** carry `video_id`, `video_title`, `published_relative` (e.g. “2 years ago”) and likes in `helpful_count`; there is no absolute date.")
    md.append("- **Articles** carry `article_platform`, `article_title`, `source_type` (`news_article` vs `product_blog`), `evidence_tier=secondary_source` and `para_order` (paragraph order); they have no author hash or rating.")
    md.append("- **Sources** is the ledger: one row per source with raw fetched vs included counts; the two Reddit threads with 0 included items (RS057, RS071) appear here only.")
    md.append("- **All Evidence** is the union in one flat table for pivot/filter; blank cells simply mean “not applicable to this source type”.")
    md.append("- **Key Findings** and **Part 1 Questions** are synthesis tables generated from the findings document; their evidence IDs are checked against the corpus at build time.")
    md.append("")

    def schema_table(cols):
        md.append("| Column | What it contains |")
        md.append("|---|---|")
        for k, desc in cols:
            md.append(f"| `{k}` | {md_cell(desc)} |")
        md.append("")

    md.append("## 3. `Sources` — one row per public source (73 rows)")
    md.append("")
    schema_table(src_cols)
    md.append("**Sample rows**")
    md.append("")
    md.append("| id | source_type | platform | title | published_date | raw | included |")
    md.append("|---|---|---|---|---|---:|---:|")
    for r in src_rows_data[:4] + [x for x in src_rows_data if x["id"] in ("RS057", "RS068")]:
        md.append(f"| {r['id']} | {md_cell(r['source_type'])} | {md_cell(r['platform'])} | {md_cell(r['title'])[:80]} | {r['published_date'] or '—'} | {r['raw_items_fetched']} | {r['included_items']} |")
    md.append("")

    md.append("## 4. `App Reviews` — one row per India app-store review (1,819 rows)")
    md.append("")
    md.append("Splitwise 1,795 (Google Play 1,259, Apple 536); Google Pay 19 (Play 16, Apple 3); PhonePe 5 (Play 2, Apple 3). "
              "Rating distribution for Splitwise: 1★ 886, 2★ 170, 3★ 117, 4★ 150, 5★ 472. Relevance: `core` 633 / `adjacent` 1,162 for Splitwise; all 24 Google Pay/PhonePe reviews are `core`.")
    md.append("")
    schema_table(review_cols)
    md.append("**Sample rows**")
    md.append("")
    md.append("| id | source_id | store | product | date | rating | excerpt (cut) |")
    md.append("|---|---|---|---|---|---:|---|")
    sample_reviews = [
        next(x for x in reviews if x["product_scope"] == "splitwise"),
        next(x for x in reviews if x["product_scope"] == "gpay"),
        next(x for x in reviews if x["product_scope"] == "phonepe"),
    ]
    for r in sample_reviews:
        md.append(f"| `{r['id']}` | {r['source_id']} | {r['store']} | {r['product_scope']} | {r['published_date']} | {r['rating']} | {md_cell(r['excerpt'])[:120]}… |")
    md.append("")

    md.append("## 5. `Reddit Posts` — one row per original post (31 rows)")
    md.append("")
    md.append("31 contributing threads out of 33 captured; 2 threads yielded no included items (RS057, RS071). Text is verbatim after PII redaction; handles are hashed.")
    md.append("")
    schema_table(post_cols)
    md.append("**Sample rows**")
    md.append("")
    md.append("| id | source_id | subreddit | date | thread_title | products_mentioned |")
    md.append("|---|---|---|---|---|---|")
    for r in posts[:4]:
        md.append(f"| `{r['id']}` | {r['source_id']} | {r['subreddit']} | {r['published_date']} | {md_cell(r['thread_title'])[:90]} | {r['products_mentioned'] or '—'} |")
    md.append("")

    md.append("## 6. `Reddit Comments` — one row per captured comment (226 rows)")
    md.append("")
    md.append("Captured comments are partial (logged-out page renders only part of each thread; see `RESEARCH_DATA.md` §2). `depth` 0 = top-level reply to the post.")
    md.append("")
    schema_table(comment_cols)
    md.append("**Sample rows**")
    md.append("")
    md.append("| id | source_id | subreddit | date | depth | helpful_count | excerpt (cut) |")
    md.append("|---|---|---|---|---:|---:|---|")
    for r in comments[:4]:
        md.append(f"| `{r['id']}` | {r['source_id']} | {r['subreddit']} | {r['published_date']} | {r['depth']} | {r['helpful_count'] or '—'} | {md_cell(r['excerpt'])[:120]}… |")
    md.append("")

    md.append("## 7. `YouTube Comments` — one row per top-level comment (13 rows)")
    md.append("")
    md.append("13 included comments from 8 of 20 selected videos (4 videos had comments disabled/empty; 8 had comments but none passed the screen). Dates are relative labels only. "
              "Composition: 5 PhonePe help/how-to, 3 Splitwise usage, 1 Google Pay split-group question, 4 on the flagged non-India couples video RS023.")
    md.append("")
    schema_table(yt_cols)
    md.append("**Sample rows**")
    md.append("")
    md.append("| id | source_id | video_id | published_relative | helpful_count | excerpt (cut) |")
    md.append("|---|---|---|---|---:|---|")
    for r in yt[:4]:
        md.append(f"| `{r['id']}` | {r['source_id']} | {r['video_id']} | {r['published_relative']} | {r['helpful_count'] or '—'} | {md_cell(r['excerpt'])[:120]}… |")
    md.append("")

    md.append("## 8. `Articles` — one row per kept paragraph (140 rows)")
    md.append("")
    md.append("14 sources (Mint, The Indian Express + 12 competitor/product blogs), 529 raw paragraphs → 140 kept (max 10 per source). All rows are `secondary_source`; competitor-blog claims are not independent evidence. "
              "Boilerplate can remain (e.g. RE-66508c41 from Mint) and must not be quoted as evidence.")
    md.append("")
    schema_table(art_cols)
    md.append("**Sample rows**")
    md.append("")
    md.append("| id | source_id | article_platform | published_date | source_type | para_order | excerpt (cut) |")
    md.append("|---|---|---|---|---|---|---|")
    picks = []
    for st in ("news_article", "product_blog"):
        picks += [x for x in articles if x["source_type"] == st][:2]
    for r in picks:
        md.append(f"| `{r['id']}` | {r['source_id']} | {md_cell(r['article_platform'])} | {r['published_date']} | {r['source_type']} | {r['para_order']} | {md_cell(r['excerpt'])[:120]}… |")
    md.append("")

    md.append("## 9. `All Evidence` — union master table (2,229 rows)")
    md.append("")
    md.append("Every evidence item with all 30 columns; blank cells mean the field does not apply to that source type. Use this sheet for cross-family filtering (e.g. `relevance=core` and `product_scope=gpay`).")
    md.append("")
    schema_table(all_cols)

    md.append("## 10. `Key Findings` — tabular summary of KF1–KF8")
    md.append("")
    md.append("Finding titles and quoted fragments are taken from §3 of `RESEARCH_FINDINGS_INITIAL.md`; connecting phrases in the evidence column are the analyst's. **Direct evidence** is quoted/observed; **AI interpretation** is analyst synthesis; **Counter-evidence / limit** records exceptions; hypotheses link to §8 of the findings doc.")
    md.append("")
    md.append("| ID | Finding | Direct evidence (quotes + IDs) | AI interpretation | Counter-evidence / limit | Hypotheses |")
    md.append("|---|---|---|---|---|---|")
    for r in KEY_FINDINGS:
        md.append(f"| **{r['finding_id']}** | {md_cell(r['finding'])} | {md_cell(r['direct_evidence'])} | {md_cell(r['ai_interpretation'])} | {md_cell(r['counter_evidence_or_limit'])} | {md_cell(r['linked_hypotheses'])} |")
    md.append("")

    md.append("## 11. `Part 1 Questions` — tabular summary of Q1–Q9")
    md.append("")
    md.append("Short answers condense §4.1–4.9 of `RESEARCH_FINDINGS_INITIAL.md`; key evidence IDs are the main IDs cited in those sections. Every ID in the two synthesis tables is validated against `data/research_corpus.json` when this script runs.")
    md.append("")
    md.append("| ID | Part 1 question | Short answer | Evidence strength | Key evidence IDs | Hypotheses |")
    md.append("|---|---|---|---|---|---|")
    for r in QUESTIONS:
        md.append(f"| **{r['q_id']}** | {md_cell(r['question'])} | {md_cell(r['short_answer'])} | {md_cell(r['evidence_strength'])} | {md_cell(r['key_evidence_ids'])} | {md_cell(r['linked_hypotheses'])} |")
    md.append("")

    md.append("## 12. Field conventions and caveats")
    md.append("")
    md.append("| Field | Values / notes |")
    md.append("|---|---|")
    md.append("| `id` | Stable content-hash evidence ID (`RE-` + 8 hex chars); resolves in `data/research_corpus.json` and Appendix A of the findings doc. Sequential `RE0001`-style IDs are obsolete. |")
    md.append("| `source_id` | Fixed ledger ID `RS001`–`RS073`; join to the `Sources` sheet. |")
    md.append("| `source_type` | `app_store_review`, `forum_thread`, `forum_comment`, `youtube_comment`, `news_article`, `product_blog`. |")
    md.append("| `family` | `app_store_review`, `reddit`, `youtube_comment`, `article`. |")
    md.append("| `evidence_tier` | `first_hand_public` (2,089) or `secondary_source` (140). |")
    md.append("| `relevance` | `core` (1,067) or `adjacent` (1,162). Keyword screen only; `adjacent` exists only for Splitwise reviews (logging/monetisation friction). |")
    md.append("| `product_scope` | Assigned from product mentions: `splitwise` 1,900; `product_agnostic` 278; `gpay` 30; `multi_product` 11; `phonepe` 10. Not a usage measure. |")
    md.append("| `published_date` | UTC date for app reviews; post/comment date for Reddit; publication date for articles; empty for YouTube (use `published_relative`). |")
    md.append("| `helpful_count` | Reddit score / YouTube like count / Apple helpful count where exposed; stored as a number in the XLSX (text in the CSVs) and blank where the platform does not expose it. |")
    md.append("| `author_key` | Irreversible hash (no raw usernames anywhere in the corpus or tables). |")
    md.append("| `redacted` | `true` only when regex PII redaction changed the text; absence of redaction does not mean the text has no self-identified details. |")
    md.append("| Raw counts | App-review raw counts (Sources sheet) count both sorts before de-duplication; Reddit raw = captured posts + comments; YouTube raw = top-level comments fetched; article raw = parsed paragraphs. |")
    md.append("")
    md.append("**Bottom line:** these tables make the evidence auditable and filterable, but they remain a convenience sample. Use them for traceable quotes and hypothesis generation; do not compute settlement rates or product shares from them.")
    md.append("")

    OUT_MD.write_text("\n".join(md), encoding="utf-8")

    print(xlsx_status)
    print(f"wrote {OUT_DIR.relative_to(ROOT)}/ CSVs: " + ", ".join(
        f"{name} ({n})" for name, n in [
            ("00_sources.csv", len(src_rows_data)), ("01_all_evidence.csv", len(all_rows)), ("02_app_reviews.csv", len(reviews)),
            ("03_reddit_posts.csv", len(posts)), ("04_reddit_comments.csv", len(comments)), ("05_youtube_comments.csv", len(yt)),
            ("06_articles.csv", len(articles)), ("07_key_findings.csv", len(KEY_FINDINGS)), ("08_part1_questions.csv", len(QUESTIONS)),
        ]))
    print(f"wrote {OUT_MD.relative_to(ROOT)} ({OUT_MD.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()

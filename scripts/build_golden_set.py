"""Build the Splitwise golden set (author-confirmed labels).

What this script does
---------------------
Reads ``data/research_corpus.json`` and writes ``data/research_golden_set.json``:
22 items = 13 stratified-random + 9 targeted, with verbatim excerpts and provenance.

LABEL PROVENANCE (read before citing)
-------------------------------------
The labels were **AI-drafted** from the verbatim excerpt using the engine's own
taxonomy, then reviewed and **confirmed as drafted by the study author** on
2026-12-25 (all 22 items, no label changes; single labeler, no independent second
annotator, not blind hand-labelling from scratch). The metadata therefore records
``label_source = "author_confirmed_ai_drafts"``, ``author_verified = true`` and
``author_verified_at``. The engine was frozen before the set was drawn and was
not tuned on it.

If the author later changes any label, record the change here as a new version
with a before/after note and re-run scripts/evaluate_golden_set.py.

Selection
---------
Sampling frame: the Splitwise-scoped research corpus (product_scope == "splitwise"),
with one deliberate exception documented in the metadata: YouTube has only 3
Splitwise-relevant comments across RS011/RS020, and the YouTube stratum is drawn
from those 3 comments (RS020's single comment is product_agnostic in the corpus).

Strata and allocation (13 random items):
    review_core      5  Splitwise app reviews, relevance=core
    review_adjacent  1  Splitwise app reviews, relevance=adjacent
    reddit_core      5  Splitwise Reddit posts/comments, relevance=core
    youtube          1  Top-level YouTube comments on RS011/RS020
    news             1  Splitwise news-article paragraphs (relevance=core)

Random draw: ``random.Random("SPLITWISE-GOLDEN-2026-12-25")``, frames sorted by
evidence ID, one ``rng.sample(frame, n)`` call per stratum in the order above.
The script replays the draw and asserts the 13 IDs below match it exactly, so the
selection can be audited / reproduced.

The 9 targeted items (G14-G22) were chosen for timing-class coverage
(the 13 random items all turned out to be ``unclear`` timing) and boundary /
adversarial cases (negated "immediately", logging lag, payout legs, range
spanning seven days). They are not random and are analysed separately from the
random 13 where it matters.

Run:  py -X utf8 scripts/build_golden_set.py
"""

from __future__ import annotations

import json
import random
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from engine import config  # noqa: E402
from engine.evaluation import validate_examples  # noqa: E402

CORPUS_PATH = ROOT / "data" / "research_corpus.json"
OUT_PATH = ROOT / "data" / "research_golden_set.json"

VERSION = "1.0"
BUILT_AT = "2026-12-25"
VERIFIED_AT = "2026-12-25T12:29:52+00:00"
SEED = "SPLITWISE-GOLDEN-2026-12-25"
LABEL_SOURCE = "author_confirmed_ai_drafts"
LABELER = (
    "AI assistant drafted the labels from the verbatim excerpt using the engine taxonomy; "
    "the study author reviewed the 22 draft labels (excerpt, labels and flags) and confirmed "
    "all 22 as drafted on 2026-12-25. Single labeler; no independent second annotator; "
    "not blind hand-labelling from scratch."
)
AUTHOR_VERIFIED = True

# ---------------------------------------------------------------------------
# Sampling design (replayed below; the embedded draw must match exactly)
# ---------------------------------------------------------------------------

STRATA = [
    {
        "key": "review_core",
        "description": "Splitwise app-store reviews (Google Play + Apple, India), relevance=core",
        "n_draw": 5,
        "frame": lambda e: (
            e.get("source_type") == "app_store_review"
            and e.get("product_scope") == "splitwise"
            and e.get("relevance") == "core"
        ),
    },
    {
        "key": "review_adjacent",
        "description": "Splitwise app-store reviews, relevance=adjacent (logging/monetisation friction only)",
        "n_draw": 1,
        "frame": lambda e: (
            e.get("source_type") == "app_store_review"
            and e.get("product_scope") == "splitwise"
            and e.get("relevance") == "adjacent"
        ),
    },
    {
        "key": "reddit_core",
        "description": "Splitwise Reddit posts/comments (forum_thread + forum_comment), relevance=core",
        "n_draw": 5,
        "frame": lambda e: (
            e.get("source_type") in ("forum_thread", "forum_comment")
            and e.get("product_scope") == "splitwise"
            and e.get("relevance") == "core"
        ),
    },
    {
        "key": "youtube",
        "description": "Top-level YouTube comments on the two Splitwise-relevant videos RS011 and RS020 (3 comments; one is product_agnostic in the corpus)",
        "n_draw": 1,
        "frame": lambda e: (
            e.get("source_type") == "youtube_comment"
            and e.get("source_id") in ("RS011", "RS020")
        ),
    },
    {
        "key": "news",
        "description": "Splitwise news-article paragraphs (secondary source), relevance=core",
        "n_draw": 1,
        "frame": lambda e: (
            e.get("source_type") == "news_article"
            and e.get("product_scope") == "splitwise"
        ),
    },
]

EXPECTED_RANDOM_DRAW = {
    "review_core": ["RE-78411cb4", "RE-18807f92", "RE-f994332b", "RE-fcfa91ed", "RE-b6aeb9df"],
    "review_adjacent": ["RE-69693265"],
    "reddit_core": ["RE-0c42687b", "RE-87b8207a", "RE-3aa4fd93", "RE-c2f996a0", "RE-df94465c"],
    "youtube": ["RE-3d858d22"],
    "news": ["RE-de75a982"],
}

# ---------------------------------------------------------------------------
# The 22 items. ``labels`` are AI drafts; see module docstring.
# Field order: id, evidence_id, selection, stratum, labels, targeting/reason.
# ---------------------------------------------------------------------------

ITEMS: list[dict] = [
    # ---------------- Stratified random (13) ----------------
    {
        "id": "G01",
        "evidence_id": "RE-78411cb4",
        "selection": "stratified_random",
        "labels": {
            "timing_category": "unclear",
            "timing_rationale": "'during months' and 'total expenses of Months' describe a monthly expense-reporting window the reviewer wants; no settlement duration is stated.",
            "evidence_type": "opinion",
            "evidence_type_rationale": "Feature request ('it should be there, it is very important') about monthly totals; no settlement event is reported, so the app-store convention gives opinion.",
            "themes": ["product_friction"],
            "theme_rationale": "Missing monthly totals in the free version is a product gap / feature request.",
            "difficulty": "clear",
            "notes": "Timing decoy: 'months' is a reporting window, not settlement timing.",
        },
    },
    {
        "id": "G02",
        "evidence_id": "RE-18807f92",
        "selection": "stratified_random",
        "labels": {
            "timing_category": "unclear",
            "timing_rationale": "No duration or settlement timing is stated; the complaint is about pricing and Pro.",
            "evidence_type": "opinion",
            "evidence_type_rationale": "General complaint about monetisation ('super greedy', 'not paying for Pro') with no specific personal settlement event.",
            "themes": ["product_friction"],
            "theme_rationale": "Paywall / Pro-pricing complaint.",
            "difficulty": "clear",
            "notes": "Tests that a monetisation complaint does not trigger a timing label.",
        },
    },
    {
        "id": "G03",
        "evidence_id": "RE-f994332b",
        "selection": "stratified_random",
        "labels": {
            "timing_category": "unclear",
            "timing_rationale": "No duration is stated; 'settle up any group spends' is praise for the app with no time frame.",
            "evidence_type": "first_hand_experience",
            "evidence_type_rationale": "Reviewer praises the app from own use ('makes it so easy to settle up any group spends... I love how your subscription model works'). A general-praise reading would give opinion.",
            "themes": [],
            "theme_rationale": "Pure praise; no problem theme is stated.",
            "difficulty": "ambiguous",
            "notes": "Positive review with no timing cue; evidence-type edge (first_hand_experience vs opinion) flagged at review. Author confirmed the drafted first_hand_experience on 2026-12-25.",
        },
    },
    {
        "id": "G04",
        "evidence_id": "RE-fcfa91ed",
        "selection": "stratified_random",
        "labels": {
            "timing_category": "unclear",
            "timing_rationale": "No settlement duration; 'limits' refers to free-tier usage limits, not timing.",
            "evidence_type": "opinion",
            "evidence_type_rationale": "General complaint and recommendation about limits and Pro pricing; no personal settlement event.",
            "themes": ["product_friction"],
            "theme_rationale": "Free-tier limits and Pro price; recommends switching to a bank app.",
            "difficulty": "clear",
            "notes": "Monetisation friction; no timing content.",
        },
    },
    {
        "id": "G05",
        "evidence_id": "RE-b6aeb9df",
        "selection": "stratified_random",
        "labels": {
            "timing_category": "unclear",
            "timing_rationale": "'limited to 3x entries per day' is a data-entry limit, not settlement timing.",
            "evidence_type": "first_hand_experience",
            "evidence_type_rationale": "Reviewer reports own use ('I've been using Splitwise for years... I was surprised to find out...').",
            "themes": ["product_friction"],
            "theme_rationale": "Entry-limit and subscription-value complaint.",
            "difficulty": "ambiguous",
            "notes": "Timing decoy: '3x entries per day' is an entry limit (cf. instruction II-01).",
        },
    },
    {
        "id": "G06",
        "evidence_id": "RE-69693265",
        "selection": "stratified_random",
        "labels": {
            "timing_category": "unclear",
            "timing_rationale": "'add more than 2 expenses in a day' is an entry limit, not settlement timing.",
            "evidence_type": "opinion",
            "evidence_type_rationale": "Warning / general complaint about the free version ('Very bad app if you want to use it for free') without a specific personal settlement event.",
            "themes": ["product_friction"],
            "theme_rationale": "Free-tier limits and ads.",
            "difficulty": "clear",
            "notes": "The only adjacent-relevance review drawn in the random sample (monetisation friction, not settlement).",
        },
    },
    {
        "id": "G07",
        "evidence_id": "RE-0c42687b",
        "selection": "stratified_random",
        "labels": {
            "timing_category": "unclear",
            "timing_rationale": "'At the end of the trip, we settle it' gives no trip length or duration, so it cannot be placed on the 0-1 / 2-7 / 8+ day scale.",
            "evidence_type": "first_hand_experience",
            "evidence_type_rationale": "Describes own group's practice ('we all friends... we have an understanding... mostly I do... mostly it's me who keeps note').",
            "themes": ["incorrect_expense_records", "group_expectations"],
            "theme_rationale": "Bill retention / auditing and attaching receipts to expenses (record accuracy) plus an assumed settle-at-end-of-trip routine.",
            "difficulty": "ambiguous",
            "notes": "Hinglish line 'Kisi k Mann mein doubt hone ka chance hi mat do. Keep it clear.' = 'give no room for doubt'; supports the record-clarity reading. No duration stated.",
        },
    },
    {
        "id": "G08",
        "evidence_id": "RE-87b8207a",
        "selection": "stratified_random",
        "labels": {
            "timing_category": "unclear",
            "timing_rationale": "No settlement timing or duration is mentioned; the comment describes how bills are allocated.",
            "evidence_type": "first_hand_experience",
            "evidence_type_rationale": "Describes own flatmate practice ('I live with my friends... I'm usually the person who goes through the bill and adds it to splitwise').",
            "themes": ["incorrect_expense_records", "group_expectations"],
            "theme_rationale": "Manual bill attribution (initials next to items) codes record accuracy; common-vs-personal rules and equal-split norms code group expectations. No problem is complained about ('pretty easy to do'), so an empty theme set is also defensible.",
            "difficulty": "ambiguous",
            "notes": "Theme judgement call: themes describe practices, not a stated complaint. Alternatives considered were [group_expectations] and []. Author confirmed the drafted [incorrect_expense_records, group_expectations] on 2026-12-25.",
        },
    },
    {
        "id": "G09",
        "evidence_id": "RE-3aa4fd93",
        "selection": "stratified_random",
        "labels": {
            "timing_category": "unclear",
            "timing_rationale": "No timing content at all; the comment only offers feedback to a founder.",
            "evidence_type": "advice",
            "evidence_type_rationale": "Offers help to the founder ('may help you launch offers or marketing strategies'); it is not a first-hand settlement account despite 'current user of Splitwise'.",
            "themes": [],
            "theme_rationale": "No problem theme is stated in this excerpt.",
            "difficulty": "adversarial",
            "notes": "Content-free meta comment; 'Haven't tried hisaab' and 'current user of Splitwise' are evidence-type traps. Alternative reading: opinion or unknown. Author confirmed the drafted advice on 2026-12-25.",
        },
    },
    {
        "id": "G10",
        "evidence_id": "RE-c2f996a0",
        "selection": "stratified_random",
        "labels": {
            "timing_category": "unclear",
            "timing_rationale": "No duration or timing is stated.",
            "evidence_type": "advice",
            "evidence_type_rationale": "Second-person recommendation to the OP ('use Splitwise and keep personal things separate').",
            "themes": ["group_expectations"],
            "theme_rationale": "Names a common-vs-personal allocation rule ('consumed jointly' vs 'personal things separate').",
            "difficulty": "ambiguous",
            "notes": "Short comment; theme is a judgement call (group_expectations vs empty). Author confirmed the drafted group_expectations on 2026-12-25.",
        },
    },
    {
        "id": "G11",
        "evidence_id": "RE-df94465c",
        "selection": "stratified_random",
        "labels": {
            "timing_category": "unclear",
            "timing_rationale": "'week 1 / week 3' is the credit-card statement cycle and 'a year' is how long the couple used Excel; neither is a settlement duration.",
            "evidence_type": "first_hand_experience",
            "evidence_type_rationale": "'We've been stuck on a shared Excel sheet for a year'; describes the author's own couple practice.",
            "themes": ["product_friction", "forgetfulness"],
            "theme_rationale": "Apps do not fit couples' half-merged money and Excel is the workaround (product friction); 'nobody remembers who owes what' (forgetfulness).",
            "difficulty": "ambiguous",
            "notes": "Timing decoys: week 1 / week 3 (card cycle), 'a year' (Excel use). The post ends with a question; first-person experience dominates. Theme alternatives (social_discomfort for 'embarrassing'; trust_and_accountability) were flagged at review; author confirmed the drafted themes on 2026-12-25.",
        },
    },
    {
        "id": "G12",
        "evidence_id": "RE-3d858d22",
        "selection": "stratified_random",
        "labels": {
            "timing_category": "unclear",
            "timing_rationale": "'before going out' describes when the group collects contributions, not how long a repayment takes; no duration is stated.",
            "evidence_type": "first_hand_experience",
            "evidence_type_rationale": "Own group's practice ('hum log... collect karte hai' = 'we collect').",
            "themes": ["product_friction"],
            "theme_rationale": "The app only logs expenses and does not fit their pre-collection / pooling workflow.",
            "difficulty": "ambiguous",
            "notes": "Hinglish: 'this app only allows expenses... but we collect contribution before going out, what about that'. Theme could also be group_expectations (pre-collection routine). Author confirmed the drafted theme on 2026-12-25.",
        },
    },
    {
        "id": "G13",
        "evidence_id": "RE-de75a982",
        "selection": "stratified_random",
        "labels": {
            "timing_category": "unclear",
            "timing_rationale": "'A user for nearly a decade' is tenure of app use, not settlement timing.",
            "evidence_type": "first_hand_experience",
            "evidence_type_rationale": "Quoted user speaks about her own practice ('I enjoy organising travel, I wouldn't take on the role of the orchestrator of a trip without the app').",
            "themes": ["group_expectations"],
            "theme_rationale": "Shifts the 'burden of accountability' from the individual to the whole group - a shared accountability norm.",
            "difficulty": "ambiguous",
            "notes": "Convention edge: Mint is a secondary_source in the corpus; evidence_type labels the quoted speaker's account. Alternative: secondary_research. Themes could also include trust_and_accountability. Author confirmed the drafted first_hand_experience and group_expectations on 2026-12-25.",
        },
    },
    # ---------------- Targeted (9) ----------------
    {
        "id": "G14",
        "evidence_id": "RE-f0d2a70c",
        "selection": "targeted",
        "targeting": {
            "goal": "timing class: fast (the only in-corpus example of same-hour group-trip settlement)",
            "reason": "Random draw produced no fast item; this is the clearest fast-settlement example in the Splitwise-scoped corpus. Non-India context: RS068 (r/Travel_Hack, USD/non-India-skewed thread) - timing-class coverage only, not an India claim.",
        },
        "labels": {
            "timing_category": "fast",
            "timing_rationale": "'every balance was paid within an hour of the final receipt being entered' = same day, 0 days. 'meeting up for a week' is trip length, not settlement.",
            "evidence_type": "first_hand_experience",
            "evidence_type_rationale": "Describes own group trip ('my last group trip... we used Splitwise and every balance was paid...').",
            "themes": [],
            "theme_rationale": "Describes a trip that settled promptly; the closing remark about group-trip expectations is not a mapped problem theme.",
            "difficulty": "clear",
            "notes": "Non-India context (RS068); used for timing-class coverage only. 'A week' is trip duration: a timing decoy.",
        },
    },
    {
        "id": "G15",
        "evidence_id": "RE-dfcf8992",
        "selection": "targeted",
        "targeting": {
            "goal": "timing class: within_7; advice-with-duration case",
            "reason": "Explicit 'within a week' phrasing in response to the same AskIndia thread as G19; product_agnostic scope (outside the Splitwise-scoped random frame).",
        },
        "labels": {
            "timing_category": "within_7",
            "timing_rationale": "'settle up within a week' = 7 days inclusive.",
            "evidence_type": "advice",
            "evidence_type_rationale": "Second-person recommendation ('Next time, make sure you...'), no personal event.",
            "themes": ["social_discomfort"],
            "theme_rationale": "Reason given is relational: after longer, people 'only remember you asking them money' - aversion to chasing / appearing petty. 'Forget the fun' is social memory, not forgetting to pay.",
            "difficulty": "ambiguous",
            "notes": "Timing is an advised norm, not observed behaviour. Theme edge (social_discomfort only vs also forgetfulness / group_expectations) flagged at review; author confirmed social_discomfort on 2026-12-25.",
        },
    },
    {
        "id": "G16",
        "evidence_id": "RE-71f9d7eb",
        "selection": "targeted",
        "targeting": {
            "goal": "timing class: within_7 vs periodic boundary (weekly batch settlement)",
            "reason": "The clearest 'settle by end of week' phrasing in the corpus; multi_product scope (Splitwise + GPay) so outside the Splitwise-scoped random frame.",
        },
        "labels": {
            "timing_category": "within_7",
            "timing_rationale": "'do it for a week and settle by end of week' = settle at 7 days. A competing reading is periodic (a weekly clearing rhythm); labelled within_7 because the text states a single end-of-week horizon (author confirmed within_7 on 2026-12-25).",
            "evidence_type": "first_hand_experience",
            "evidence_type_rationale": "Reports own house practice ('we 6 people shared 3 rooms... we used splitwise... it ws actually nice') with an advisory tail.",
            "themes": [],
            "theme_rationale": "Positive description and advice; no problem theme is stated. group_expectations is a plausible addition if the weekly settling routine is read as a norm.",
            "difficulty": "ambiguous",
            "notes": "Multi-product scope: mentions Splitwise and paying through GPay from the app. Timing edge (within_7 vs periodic) and themes edge ([] vs group_expectations) flagged at review; author confirmed within_7 and [] on 2026-12-25.",
        },
    },
    {
        "id": "G17",
        "evidence_id": "RE-e553e6f9",
        "selection": "targeted",
        "targeting": {
            "goal": "timing class: periodic; adversarial negated 'immediately'",
            "reason": "Rhetorical 'Do we immediately settle up? Nah... monthly once settle pannuvom' is the clearest negated-immediate trap and a real monthly clearing rhythm.",
        },
        "labels": {
            "timing_category": "periodic",
            "timing_rationale": "'Do we immediately settle up? Nah... monthly once settle pannuvom' = we settle once a month by design. 'Immediately' is negated and must not be read as fast.",
            "evidence_type": "first_hand_experience",
            "evidence_type_rationale": "Own group's practice ('My friends insist me to use... we go out too frequently... monthly once settle pannuvom... we cycle payments among ourselves').",
            "themes": ["group_expectations", "convenience_and_fewer_transfers"],
            "theme_rationale": "Monthly settling routine and friends insisting on the app (group expectations); cycling payments so balances stay low (netting / fewer transfers).",
            "difficulty": "adversarial",
            "notes": "Adversarial: negated 'immediately'; Tamil-English ('monthly once settle pannuvom' = 'we settle monthly once'; 'balance avvlo varaadhu' = 'balance does not build up').",
        },
    },
    {
        "id": "G18",
        "evidence_id": "RE-2945fd36",
        "selection": "targeted",
        "targeting": {
            "goal": "timing class: periodic; advice containing 'periodically'",
            "reason": "Short advice comment in the same r/india thread as G16 that names 'periodically' plus the awkward-conversation reason.",
        },
        "labels": {
            "timing_category": "periodic",
            "timing_rationale": "'clear your dues periodically' describes an intentional recurring clearing rhythm.",
            "evidence_type": "advice",
            "evidence_type_rationale": "Second-person recommendation to the OP ('You should use splitwise and clear your dues...').",
            "themes": ["social_discomfort"],
            "theme_rationale": "'Avoids awkward conversations like this' - asking for money is socially awkward.",
            "difficulty": "ambiguous",
            "notes": "Advice; timing is a recommended rhythm, not an observed duration.",
        },
    },
    {
        "id": "G19",
        "evidence_id": "RE-9584df9e",
        "selection": "targeted",
        "targeting": {
            "goal": "timing class: after_7; multi-duration post about friends who have not paid",
            "reason": "The original post behind G15: 'few weeks, few in months... (>1 year)' plus nudges 'no luck', 'email reminders' and 'look cheap'.",
        },
        "labels": {
            "timing_category": "after_7",
            "timing_rationale": "'Most of my friends pay back in few weeks, few in months... a few who haven't paid me back in a while (>1 year)' - all stated durations exceed 7 days.",
            "evidence_type": "first_hand_experience",
            "evidence_type_rationale": "Describes own friend circle and own follow-up attempts ('I have tried sending nudges...').",
            "themes": ["social_discomfort", "trust_and_accountability"],
            "theme_rationale": "'I don't want to look cheap by asking' (social discomfort); friends who have not paid for >1 year and 'doesn't even care for paying back' (trust / accountability).",
            "difficulty": "ambiguous",
            "notes": "Timing: 'few weeks' is read as more than 7 days (>= 3 weeks); author confirmed after_7 on 2026-12-25. Records nudges 'no luck' and email reminders - relevant to the no-reminders constraint.",
        },
    },
    {
        "id": "G20",
        "evidence_id": "RE-022da486",
        "selection": "targeted",
        "targeting": {
            "goal": "timing class: after_7; salary-timed repayment (liquidity, not unwillingness)",
            "reason": "Explicit 'waited till next month... (when salary arrives)' and 'next or next to next month's salary' - the clearest salary-linked after-7 case in the Splitwise-scoped corpus.",
        },
        "labels": {
            "timing_category": "after_7",
            "timing_rationale": "'waited till next month for every one to settle (when salary arrives)' and 'repay on next or next to next month's salary' = well beyond 7 days. 'Settle at the end of the trip' alone gives no duration.",
            "evidence_type": "first_hand_experience",
            "evidence_type_rationale": "Own practice ('I have even paid for whole trips and waited till next month... when I had surplus cash').",
            "themes": ["cash_flow_constraints"],
            "theme_rationale": "Waiting for salary and friends disclosing a cash crunch; repayment on next / next-to-next month's salary.",
            "difficulty": "clear",
            "notes": "Delay is explicitly tied to salary timing / liquidity, not unwillingness - supports KF2.",
        },
    },
    {
        "id": "G21",
        "evidence_id": "RE-73c140e3",
        "selection": "targeted",
        "targeting": {
            "goal": "timing decoy: '2 days after the trip to just add everything' is logging lag, not settlement",
            "reason": "Adversarial numeric-duration decoy ('2 days') attached to recording; shares a thread with G09.",
        },
        "labels": {
            "timing_category": "unclear",
            "timing_rationale": "'took us 2 days after the trip to just add everything' is logging / entry lag, not settlement timing.",
            "evidence_type": "first_hand_experience",
            "evidence_type_rationale": "Own trip ('I introduced this to my group of friends and it took us 2 days...').",
            "themes": ["product_friction"],
            "theme_rationale": "Daily limits, edits counted as entries, and slow post-trip entry. incorrect_expense_records (late entries) is a plausible extra theme.",
            "difficulty": "adversarial",
            "notes": "Adversarial timing decoy: '2 days' refers to recording after the trip, not repayment.",
        },
    },
    {
        "id": "G22",
        "evidence_id": "RE-742d64d6",
        "selection": "targeted",
        "targeting": {
            "goal": "adversarial payout delay: two 3-5 business-day legs spanning the 7-day boundary",
            "reason": "The only Splitwise Pay payout-delay review in the corpus; tests payout-delay classification and boundary crossing.",
        },
        "labels": {
            "timing_category": "unclear",
            "timing_rationale": "Payout legs: pending '3-5 business days' then withdrawal '3-5 business days' - the combined 6-10 business days crosses the 7-day boundary, and the delay is a payout/product delay, not debtor settlement.",
            "evidence_type": "opinion",
            "evidence_type_rationale": "Sarcastic warning about Splitwise Pay ('Use splitwise pay!') without a clear personal transaction event.",
            "themes": ["product_friction"],
            "theme_rationale": "Payout / withdrawal delays, app-only access, personal details and bank connection required.",
            "difficulty": "adversarial",
            "notes": "Adversarial: two 3-5 business-day legs; the range crosses 7 days -> unclear (cf. II-02, II-03). No clear first-person event, so opinion.",
        },
    },
]


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def item_title(e: dict) -> str:
    for key in ("review_title", "thread_title", "video_title", "article_title", "title"):
        val = e.get(key)
        if isinstance(val, str) and val.strip():
            return val.strip()
    return ""


def replay_random_draw(evidence: list[dict]) -> tuple[dict[str, list[str]], dict[str, int]]:
    """Replay the stratified draw exactly as documented; return (draw, frame_sizes)."""
    rng = random.Random(SEED)
    draw: dict[str, list[str]] = {}
    frame_sizes: dict[str, int] = {}
    for s in STRATA:
        frame = sorted(e["id"] for e in evidence if s["frame"](e))
        frame_sizes[s["key"]] = len(frame)
        draw[s["key"]] = rng.sample(frame, s["n_draw"])
    return draw, frame_sizes


def corpus_stratum_for(e: dict) -> str:
    """Which random-draw frame (if any) an item belongs to."""
    for s in STRATA:
        if s["frame"](e):
            return s["key"]
    return "outside_splitwise_random_frame"


def validate_labels(item: dict) -> None:
    labels = item["labels"]
    if labels["timing_category"] not in config.TIMING_CATEGORIES:
        raise SystemExit(f"{item['id']}: bad timing_category {labels['timing_category']!r}")
    if labels["evidence_type"] not in config.EVIDENCE_TYPES:
        raise SystemExit(f"{item['id']}: bad evidence_type {labels['evidence_type']!r}")
    for theme in labels["themes"]:
        if theme not in config.THEMES:
            raise SystemExit(f"{item['id']}: bad theme {theme!r}")
    if labels["difficulty"] not in ("clear", "ambiguous", "adversarial"):
        raise SystemExit(f"{item['id']}: bad difficulty {labels['difficulty']!r}")
    for key in ("timing_rationale", "evidence_type_rationale", "theme_rationale", "notes"):
        if not labels.get(key):
            raise SystemExit(f"{item['id']}: missing {key}")
        if len(labels[key]) > 590:
            # engine.evaluation.validate_examples truncates at 600 chars; keep drafts intact.
            raise SystemExit(f"{item['id']}: {key} is {len(labels[key])} chars (limit 590)")


def build() -> dict:
    corpus = json.loads(CORPUS_PATH.read_text(encoding="utf-8"))
    evidence = corpus["evidence"]
    sources = {s["id"]: s for s in corpus["sources"]}
    by_id = {e["id"]: e for e in evidence}

    # 1) Replay the documented random draw and require an exact match.
    draw, frame_sizes = replay_random_draw(evidence)
    if draw != EXPECTED_RANDOM_DRAW:
        raise SystemExit(
            "Random draw replay does not match the embedded selection!\n"
            f"expected: {EXPECTED_RANDOM_DRAW}\nreplayed: {draw}"
        )
    random_positions = {
        eid: (stratum, pos + 1)
        for stratum, ids in draw.items()
        for pos, eid in enumerate(ids)
    }

    # 2) Validate the item list.
    if len(ITEMS) != 22:
        raise SystemExit(f"expected 22 items, found {len(ITEMS)}")
    ids = [it["id"] for it in ITEMS]
    if ids != [f"G{i:02d}" for i in range(1, 23)]:
        raise SystemExit("item ids must be G01..G22 in order")
    ev_ids = [it["evidence_id"] for it in ITEMS]
    if len(set(ev_ids)) != len(ev_ids):
        raise SystemExit("duplicate evidence_id in ITEMS")
    missing = [eid for eid in ev_ids if eid not in by_id]
    if missing:
        raise SystemExit(f"evidence ids not in corpus: {missing}")

    random_items = [it for it in ITEMS if it["selection"] == "stratified_random"]
    targeted_items = [it for it in ITEMS if it["selection"] == "targeted"]
    if len(random_items) != 13 or len(targeted_items) != 9:
        raise SystemExit("expected 13 random + 9 targeted items")
    for it in random_items:
        eid = it["evidence_id"]
        if eid not in random_positions:
            raise SystemExit(f"{it['id']}: {eid} is not part of the replayed random draw")
        stratum, pos = random_positions[eid]
        it["stratum"] = stratum
        it["random_draw"] = {"seed": SEED, "stratum": stratum, "position": pos, "of": len(draw[stratum])}
    if {it["evidence_id"] for it in random_items} != {eid for ids_ in draw.values() for eid in ids_}:
        raise SystemExit("random items do not match the replayed draw exactly")
    for it in targeted_items:
        it["stratum"] = "targeted"
        if not (it.get("targeting") or {}).get("goal"):
            raise SystemExit(f"{it['id']}: targeted item needs targeting.goal")

    # 3) Assemble items with verbatim text and provenance.
    out_items: list[dict] = []
    for it in ITEMS:
        validate_labels(it)
        e = by_id[it["evidence_id"]]
        src = sources[e["source_id"]]
        text = e["excerpt"]
        if not isinstance(text, str) or len(text) < 8:
            raise SystemExit(f"{it['id']}: excerpt missing/too short")
        if len(text) > 6000:
            raise SystemExit(f"{it['id']}: excerpt unexpectedly long ({len(text)})")
        source_meta = {
            "source_key": e["source_id"],
            "url": e.get("url", ""),
            "platform": src.get("platform", ""),
            "title": item_title(e),
            "source_type": e.get("source_type", ""),
            "published_date": e.get("published_date") or "",
        }
        provenance = {
            "evidence_id": e["id"],
            "source_id": e["source_id"],
            "source_type": e.get("source_type", ""),
            "family": e.get("family", ""),
            "relevance": e.get("relevance", ""),
            "product_scope": e.get("product_scope", ""),
            "products_mentioned": list(e.get("products_mentioned") or []),
            "evidence_tier": e.get("evidence_tier", ""),
            "independent_experience": e.get("independent_experience"),
            "published_date": e.get("published_date"),
            "published_relative": e.get("published_relative"),
            "store": e.get("store"),
            "subreddit": e.get("subreddit"),
            "article_platform": e.get("article_platform"),
            "rating": e.get("rating"),
            "helpful_count": e.get("helpful_count"),
            "app_version": e.get("app_version"),
            "author_key": e.get("author_key", ""),
            "external_id": e.get("external_id", ""),
            "discussion_id": e.get("discussion_id", ""),
            "url": e.get("url", ""),
            "source_title": src.get("title", ""),
            "source_url": src.get("url", ""),
            "corpus_stratum": corpus_stratum_for(e),
            "corpus_built_at": corpus.get("metadata", {}).get("built_at", ""),
        }
        item = {
            "id": it["id"],
            "evidence_id": it["evidence_id"],
            "selection": it["selection"],
            "stratum": it["stratum"],
            "label_status": LABEL_SOURCE,
            "text": text,
            "source": source_meta,
            "provenance": provenance,
            "labels": {**it["labels"], "themes": list(it["labels"]["themes"])},
        }
        if it["selection"] == "stratified_random":
            item["random_draw"] = it["random_draw"]
        else:
            item["targeting"] = it["targeting"]
        out_items.append(item)

    # 4) Structural validation through the engine's own example validator
    #    (map labels -> human_labels in memory only; the file keeps "labels").
    examples_for_validation = [
        {
            "id": it["id"],
            "text": it["text"],
            "source": it["source"],
            "external_id": it["evidence_id"],
            "human_labels": it["labels"],
        }
        for it in out_items
    ]
    validated = validate_examples(examples_for_validation, label_source=LABEL_SOURCE)
    if len(validated) != 22:
        raise SystemExit("engine validate_examples did not return 22 rows")

    # 5) Counts.
    by_timing = Counter(it["labels"]["timing_category"] for it in out_items)
    by_evidence = Counter(it["labels"]["evidence_type"] for it in out_items)
    by_difficulty = Counter(it["labels"]["difficulty"] for it in out_items)
    theme_counts: Counter = Counter()
    empty_themes = 0
    for it in out_items:
        if it["labels"]["themes"]:
            theme_counts.update(it["labels"]["themes"])
        else:
            empty_themes += 1
    by_selection = Counter(it["selection"] for it in out_items)
    by_stratum = Counter(it["stratum"] for it in out_items)
    by_evidence_family = Counter(it["provenance"]["source_type"] for it in out_items)

    metadata = {
        "title": "Splitwise golden set (author-confirmed labels)",
        "version": VERSION,
        "built_at": BUILT_AT,
        "status": (
            "Author-confirmed. The 22 labels were AI-drafted from the verbatim excerpts, then reviewed "
            "and confirmed AS DRAFTED by the study author on 2026-12-25 (all 22 items, no label changes; "
            "single labeler, no independent second annotator, not blind hand-labelling from scratch). "
            "Any later label change is a new version with a before/after note."
        ),
        "label_source": LABEL_SOURCE,
        "labeler": LABELER,
        "author_verified": AUTHOR_VERIFIED,
        "author_verified_at": VERIFIED_AT,
        "author_verification": {
            "date": "2026-12-25",
            "confirmed_by": "Study author",
            "decision": "Confirmed all 22 draft labels as drafted; no label changes.",
            "basis": (
                "22-row review table (excerpt, draft timing/type/themes, difficulty and flags) shown to the "
                "author, with full texts and rationales in docs/GOLDEN_SET_REVIEW_SHEET.md and "
                "docs/GOLDEN_SET_EVALUATION.md."
            ),
            "label_changes_after_confirmation": "none",
        },
        "verification": {
            "required": False,
            "state": "author_confirmed_as_drafted",
            "instructions": (
                "Review record only. Each item's labels (timing_category, evidence_type, themes, difficulty) "
                "were compared with the verbatim text; items tagged 'ambiguous' or 'adversarial' carry notes "
                "on the alternative readings considered at review."
            ),
            "how_to_finalise": (
                "Completed 2026-12-25: label_source='author_confirmed_ai_drafts', author_verified=true. "
                "If any label is changed later, bump the version, log the change here, rebuild and re-run "
                "scripts/evaluate_golden_set.py (keeping the pre-change numbers on record)."
            ),
        },
        "framing": "Splitwise (product locked 2026-12-25)",
        "purpose": (
            "Hold-out quality evaluation of the deterministic analyzer on real Splitwise-scoped public "
            "evidence, using the same taxonomy as data/benchmark.json. Separate from the benchmark: "
            "the benchmark was inspected during rule development; this golden set was drawn after the "
            "rules were frozen, from the real research corpus, and its AI-drafted labels were then "
            "reviewed and confirmed as drafted by the study author."
        ),
        "corpus": {
            "file": "data/research_corpus.json",
            "built_at": corpus.get("metadata", {}).get("built_at", ""),
            "evidence_total": len(evidence),
            "sources_total": len(corpus["sources"]),
        },
        "sample_design": {
            "type": "two-part non-probability design: stratified random draw (13) + targeted judgemental cases (9)",
            "random_part": {
                "n": 13,
                "seed": SEED,
                "rng": "Python random.Random(seed); one rng.sample(sorted_frame, n) per stratum in listed order",
                "frame": "Splitwise-scoped research corpus (product_scope == 'splitwise'), except the youtube stratum which is defined as the top-level comments on RS011/RS020 (3 comments)",
                "strata": [
                    {"key": s["key"], "n_draw": s["n_draw"], "frame_size": frame_sizes[s["key"]], "description": s["description"]}
                    for s in STRATA
                ],
                "drawn": draw,
                "note": (
                    "All 13 random items carry timing label unclear: Splitwise public evidence is dominated by "
                    "monetisation/entry-limit reviews and the discussion posts seldom state a settlement duration. "
                    "The random part therefore measures agreement on non-timing fields and on 'no timing stated' "
                    "items; timing-class coverage comes from the targeted 9."
                ),
            },
            "targeted_part": {
                "n": 9,
                "method": "judgemental selection for timing-class coverage (fast, within_7, periodic, after_7) and boundary/adversarial cases",
                "ids": [it["id"] for it in out_items if it["selection"] == "targeted"],
                "goals": {it["id"]: it["targeting"]["goal"] for it in out_items if it["selection"] == "targeted"},
                "note": (
                    "Targeted items are not a random sample and must be reported separately from the random 13. "
                    "G15 (product_agnostic scope) and G16 (multi_product scope) fall outside the Splitwise-scoped random frame; "
                    "G14 comes from RS068, a non-India-context thread, and is used for timing-class coverage only."
                ),
            },
        },
        "timing_definition": (
            "fast = 0-1 days (same day, immediately, next day); within_7 = 2-7 days inclusive; "
            "after_7 = 8+ days or non-payment reported at 8+ days; periodic = intentional recurring "
            "settlement rhythm (e.g. monthly); unclear = no duration, a range crossing 7 days, or timing "
            "of something else (logging, entry limits, card cycles, payout legs)."
        ),
        "label_conventions": [
            "Timing labels describe what the text states; they never assume a cause or unwillingness to pay.",
            "Payout, refund and withdrawal delays are classified by the stated delay itself, without claiming a debtor was late.",
            "Theme labels are multi-label and may be empty when no problem theme is stated; themes code the problem/behaviour named in the excerpt, not the whole thread.",
            "App-store reviews reporting the reviewer's own use are first_hand_experience; feature requests, warnings and general complaints without a personal experience event are opinion; forum recommendations to another person are advice.",
            "A quoted user speaking about their own practice inside a news article is labelled first_hand_experience here (convention edge flagged at review on G13; alternative: secondary_research).",
            "When a text offers both a first-hand account and general advice, first_hand_experience is used when the first-person account carries the timing evidence (G16, G20).",
            "A single 'within a week' / 'by end of week' horizon is within_7; a recurring 'monthly'/'periodically' rhythm is periodic. The within_7-vs-periodic edge on G16 was flagged at review; the author confirmed within_7 on 2026-12-25.",
        ],
        "counts": {
            "examples": len(out_items),
            "by_selection": dict(by_selection),
            "by_stratum": dict(by_stratum),
            "by_timing": {k: by_timing.get(k, 0) for k in config.TIMING_CATEGORIES},
            "by_evidence_type": {k: by_evidence.get(k, 0) for k in config.EVIDENCE_TYPES if by_evidence.get(k, 0)},
            "by_difficulty": {k: by_difficulty.get(k, 0) for k in ("clear", "ambiguous", "adversarial")},
            "by_source_type": dict(by_evidence_family),
            "by_theme": {k: theme_counts.get(k, 0) for k in config.THEMES if theme_counts.get(k, 0)},
            "empty_theme_sets": empty_themes,
        },
        "caveats": [
            "Labels were AI-drafted from verbatim text and then confirmed as drafted by the study author on 2026-12-25 (single labeler, no label changes). There is no independent second annotator and no inter-annotator agreement; the confirmation is not blind hand-labelling from scratch.",
            "Small n (22) and a non-probability design: not a representative sample of Splitwise users or expenses; no prevalence or population accuracy claims.",
            "Per-class n is tiny (fast 1, within_7 2, after_7 2, periodic 2, unclear 15): per-class results are descriptive only.",
            "13/22 items are one random draw from a complaint-skewed public corpus; 14/22 are app-store reviews; the youtube and news strata contribute one random item each.",
            "Targeted items were chosen by the analyst for class coverage and adversarial value; they are not independent of the analyst's knowledge of the taxonomy.",
            "RS068 (G14) is non-India context; G15 is product_agnostic and G16 is multi_product scope. These are flagged per item and excluded from India-specific or Splitwise-only claims.",
            "The deterministic rules were frozen before this set was drawn; any later rule change must be logged as a before/after revision, like the benchmark.",
            "Labels describe the excerpt only; the original thread/review context beyond the excerpt is not available.",
        ],
        "field_notes": {
            "labels vs human_labels": (
                "The file keeps the key 'labels' (not 'human_labels') because the labels were AI-drafted and "
                "author-confirmed as drafted, not hand-labelled from scratch. scripts/evaluate_golden_set.py maps "
                "labels -> human_labels in memory when calling the engine's evaluator (persist=False); the run is "
                "not written to data/engine.db."
            ),
            "evidence_id": "Stable content-hash ID in data/research_corpus.json (resolves to source_id, url, excerpt and provenance).",
            "selection": "stratified_random (one of the 13 from the seeded draw) or targeted (judgemental, with targeting.goal/reason).",
            "stratum": "Sampling stratum for random items ('review_core', 'review_adjacent', 'reddit_core', 'youtube', 'news'); 'targeted' for the judgemental items.",
        },
    }

    golden = {
        "metadata": metadata,
        "items": out_items,
    }
    return golden


def main() -> None:
    golden = build()
    OUT_PATH.write_text(json.dumps(golden, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    meta = golden["metadata"]
    counts = meta["counts"]
    print(f"wrote {OUT_PATH.relative_to(ROOT)} ({OUT_PATH.stat().st_size:,} bytes)")
    print(f"items: {counts['examples']} | selection: {counts['by_selection']} | stratum: {counts['by_stratum']}")
    print(f"timing: {counts['by_timing']}")
    print(f"evidence_type: {counts['by_evidence_type']}")
    print(f"difficulty: {counts['by_difficulty']}")
    print(f"themes: {counts['by_theme']} | empty theme sets: {counts['empty_theme_sets']}")
    print(f"label_source: {meta['label_source']} | author_verified: {meta['author_verified']}")
    print("sampling frame sizes: " + ", ".join(
        f"{s['key']}={s['frame_size']}(draw {s['n_draw']})" for s in meta["sample_design"]["random_part"]["strata"]
    ))


if __name__ == "__main__":
    main()

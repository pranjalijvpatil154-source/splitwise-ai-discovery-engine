"""Build the held-out, human-labelled quality benchmark (Mode 6).

The benchmark is deliberately kept OUT of the seed corpus so the deterministic
analyzer can be evaluated on examples it was never tuned on. Sources:

* Hacker News comments: data/_bench_comments.json (dumped from the public
  Algolia API during corpus construction; held out from data/seed_corpus.json).
* App Store reviews: data/_fetch_cache/*.json (public Apple RSS customer-review
  feeds fetched during corpus construction; reviews in the seed are excluded).

Labels (timing category, evidence type, themes) and rationales are assigned by
the study author. They are a single-labeler reference, not a gold standard; see
docs/QUALITY_EVALUATION.md for limitations.

Run from the project root:

    py scripts/build_benchmark.py
"""

from __future__ import annotations

import glob
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from engine.utils import author_key, clean_text, utc_now  # noqa: E402

OUT = ROOT / "data" / "benchmark.json"
SEED = ROOT / "data" / "seed_corpus.json"
HN_COMMENTS = ROOT / "data" / "_bench_comments.json"
CACHE_DIR = ROOT / "data" / "_fetch_cache"


# ---------------------------------------------------------------------------
# Curated selection. Each entry: provenance + human labels.
# `source_key` refers to the seed source whose metadata (platform, title, URL,
# source_type) describes the public source the example came from. The example
# itself is NOT in the seed corpus.
# ---------------------------------------------------------------------------

SPECS = [
    # --- fast (0-1 days) -----------------------------------------------------
    {
        "id": "B01", "kind": "hn", "source_key": "S001", "external_id": "9786107",
        "timing_category": "fast",
        "timing_rationale": "The author collects repayment “right then and there” (same moment), which is 0 days.",
        "evidence_type": "first_hand_experience",
        "evidence_type_rationale": "Reports the author's own practice of getting people to pay on the spot.",
        "themes": [],
        "theme_rationale": "Short excerpt; no problem theme is stated (this is a tactic, not a complaint).",
        "difficulty": "clear",
        "notes": "A direct fast-settlement behaviour, rare in public feedback.",
    },
    {
        "id": "B02", "kind": "hn", "source_key": "S005", "external_id": "5340857",
        "timing_category": "fast",
        "timing_rationale": "“The rest Venmo what they owe on the spot” describes immediate (same-day) repayment.",
        "evidence_type": "first_hand_experience",
        "evidence_type_rationale": "Describes the author's own group practice (“I eat in large groups often… we… the rest Venmo…”).",
        "themes": [],
        "theme_rationale": "Prefers a payment method; no shared-expense problem theme is claimed.",
        "difficulty": "clear",
        "notes": "“On the spot” is settlement timing, not a product feature description.",
    },
    # --- within seven days (2-7 days) ---------------------------------------
    {
        "id": "B03", "kind": "apple", "source_key": "S201", "external_id": "14669468970",
        "timing_category": "within_7",
        "timing_rationale": "The author says they cannot withdraw the full amount “for a week” (7 days), delaying access to their own money.",
        "evidence_type": "first_hand_experience",
        "evidence_type_rationale": "The reviewer reports their own rent situation and attempted withdrawal.",
        "themes": ["product_friction"],
        "theme_rationale": "Withdrawal cap and paywall features block the money movement; the app adds steps/delays.",
        "difficulty": "clear",
        "notes": "Payout/withdrawal delay, not a debtor being late.",
    },
    {
        "id": "B04", "kind": "apple", "source_key": "S203", "external_id": "14832793379",
        "timing_category": "within_7",
        "timing_rationale": "One week since a friend's transfer and the funds have still not appeared; at the 7-day boundary and still unsettled.",
        "evidence_type": "first_hand_experience",
        "evidence_type_rationale": "The reviewer describes their own account and missing transfer.",
        "themes": ["product_friction"],
        "theme_rationale": "Confusing withdrawal/visibility information and missing funds in the app.",
        "difficulty": "ambiguous",
        "notes": "Unsettled at day 7; still inside the within-7 window rather than after-7 (duration has not yet exceeded seven days).",
    },
    # --- after seven days (8+ days) -----------------------------------------
    {
        "id": "B05", "kind": "apple", "source_key": "S201", "external_id": "14443759689",
        "timing_category": "after_7",
        "timing_rationale": "“Over 4 weeks” (about a month) to withdraw $2,000 because of a weekly withdrawal cap.",
        "evidence_type": "first_hand_experience",
        "evidence_type_rationale": "The reviewer reports their own withdrawal experience.",
        "themes": ["product_friction", "trust_and_accountability"],
        "theme_rationale": "Withdrawal cap / payout delay is product friction; “held my money hostage” expresses lost trust.",
        "difficulty": "clear",
        "notes": "Payout delay; no debtor behaviour is implied.",
    },
    {
        "id": "B06", "kind": "apple", "source_key": "S201", "external_id": "14561015566",
        "timing_category": "after_7",
        "timing_rationale": "“Three weeks” to get their own money back from a recent transaction.",
        "evidence_type": "first_hand_experience",
        "evidence_type_rationale": "The reviewer describes their own recent transfer experience.",
        "themes": ["product_friction", "trust_and_accountability"],
        "theme_rationale": "Transfer limit delays access to funds; “I feel very scammed”, interest and small-print suspicion signal distrust.",
        "difficulty": "clear",
        "notes": "The reviewer speculates about the company's motive; the label only records the concern, not its truth.",
    },
    {
        "id": "B07", "kind": "hn", "source_key": "S007", "external_id": "14834654",
        "timing_category": "after_7",
        "timing_rationale": "Friends covered the author, who “made sure to pay them back when I could (a few months later)”.",
        "evidence_type": "first_hand_experience",
        "evidence_type_rationale": "The commenter reports their own experience of being covered and repaying.",
        "themes": ["cash_flow_constraints"],
        "theme_rationale": "Repayment waited until the author could afford it; no unwillingness or social discomfort is reported.",
        "difficulty": "clear",
        "notes": "Delayed repayment tied to ability to pay, not intent.",
    },
    {
        "id": "B08", "kind": "hn", "source_key": "S007", "external_id": "14835395",
        "timing_category": "after_7",
        "timing_rationale": "A Venmo transfer was blocked for “over a week” by frozen accounts; the author says a cheque by post would have been 6 days faster.",
        "evidence_type": "first_hand_experience",
        "evidence_type_rationale": "The commenter reports their own failed attempt to send money to a friend.",
        "themes": ["product_friction"],
        "theme_rationale": "Payment-rail account freeze blocked the transfer; the issue is the payment path, not a person.",
        "difficulty": "ambiguous",
        "notes": "Rail failure rather than debtor lateness; still a >7-day delay in money reaching the recipient.",
    },
    # --- intentional periodic settlement ------------------------------------
    {
        "id": "B09", "kind": "apple", "source_key": "S203", "external_id": "13801707046",
        "timing_category": "periodic",
        "timing_rationale": "A monthly settle-up rhythm (prompted by the monthly reminder) is described as intentional and helpful.",
        "evidence_type": "first_hand_experience",
        "evidence_type_rationale": "The reviewer describes their own arrangement with a housemate.",
        "themes": ["forgetfulness"],
        "theme_rationale": "The reminder prevents the reviewer from being late; the mechanism is memory/visibility.",
        "difficulty": "ambiguous",
        "notes": "No single repayment duration is given; the recurring monthly rhythm is the timing evidence.",
    },
    {
        "id": "B10", "kind": "apple", "source_key": "S204", "external_id": "9899485596",
        "timing_category": "periodic",
        "timing_rationale": "The reviewer and roommates “pay back our balances at the end of each month” — an intentional monthly rhythm.",
        "evidence_type": "first_hand_experience",
        "evidence_type_rationale": "The reviewer reports their own vacation and roommate usage.",
        "themes": ["convenience_and_fewer_transfers"],
        "theme_rationale": "Batches expenses instead of “constantly venmoing”, settling once at the end of the month.",
        "difficulty": "ambiguous",
        "notes": "“All at once in the end” for the trip is not periodic by itself; the monthly roommate rhythm decides the label.",
    },
    {
        "id": "B11", "kind": "hn", "source_key": "S008", "external_id": "22130019",
        "timing_category": "periodic",
        "timing_rationale": "The couple's routine is “I pay with my card, tally it up, then you Venmo me your half at the end of the month”.",
        "evidence_type": "first_hand_experience",
        "evidence_type_rationale": "The commenter describes their own relationship finances and budgeting routine.",
        "themes": ["convenience_and_fewer_transfers", "product_friction"],
        "theme_rationale": "Tallying up and paying once a month batches transfers; manually splitting each transaction in YNAB is called “very very tedious”.",
        "difficulty": "clear",
        "notes": "Monthly rhythm applies to this specific routine, not every periodic example.",
    },
    {
        "id": "B12", "kind": "hn", "source_key": "S007", "external_id": "14834148",
        "timing_category": "periodic",
        "timing_rationale": "Every week, whoever owed the most paid the Wednesday dinner bill — a recurring weekly settlement routine.",
        "evidence_type": "first_hand_experience",
        "evidence_type_rationale": "The commenter built the website and describes their own friend group's practice.",
        "themes": ["group_expectations", "convenience_and_fewer_transfers"],
        "theme_rationale": "A group rule (“whoever owed the most… paid the bill”) keeps debt low by netting instead of individual transfers.",
        "difficulty": "clear",
        "notes": "Settlement by offsetting against the bill, not cash transfers.",
    },
    {
        "id": "B13", "kind": "hn", "source_key": "S008", "external_id": "22131217",
        "timing_category": "periodic",
        "timing_rationale": "Proposes comparing tagged sums “at the end of the month”, a recurring monthly reconciliation.",
        "evidence_type": "advice",
        "evidence_type_rationale": "Suggests a method to others (“another way would be…”); no first-person experience event.",
        "themes": ["convenience_and_fewer_transfers", "group_expectations"],
        "theme_rationale": "“Balancing act instead of transferring money” offsets debts; “your turn to pay / whoever is behind, pays today” is a group rule.",
        "difficulty": "ambiguous",
        "notes": "Advice, so the timing describes a proposed rhythm rather than an observed repayment.",
    },
    # --- unclear -------------------------------------------------------------
    {
        "id": "B14", "kind": "apple", "source_key": "S201", "external_id": "14541420560",
        "timing_category": "unclear",
        "timing_rationale": "No settlement duration is stated; “monthly balance” is the email cadence, not how long a payment took.",
        "evidence_type": "first_hand_experience",
        "evidence_type_rationale": "The reviewer describes their own out-of-app payment and support interaction.",
        "themes": ["product_friction"],
        "theme_rationale": "No clear settle-up option and unhelpful help articles for payments made outside the app.",
        "difficulty": "adversarial",
        "notes": "“Monthly” is a reminder/email frequency, not a settlement rhythm.",
    },
    {
        "id": "B15", "kind": "apple", "source_key": "S203", "external_id": "14158226925",
        "timing_category": "unclear",
        "timing_rationale": "“Best part of a week” refers to how long it takes to enter all expenses under the daily entry limit, not to repayment.",
        "evidence_type": "first_hand_experience",
        "evidence_type_rationale": "The reviewer reports their own past and expected use of the app.",
        "themes": ["product_friction"],
        "theme_rationale": "Per-member subscription requirement and daily entry limits make recording laborious.",
        "difficulty": "adversarial",
        "notes": "Recording delay must not be classified as settlement timing.",
    },
    {
        "id": "B16", "kind": "apple", "source_key": "S201", "external_id": "14722606439",
        "timing_category": "unclear",
        "timing_rationale": "The stated withdrawal delay is “at least 5 days up to weeks”, a range that spans the seven-day boundary.",
        "evidence_type": "opinion",
        "evidence_type_rationale": "An app-store review that warns other users not to pay through the app; under the app-store convention a review with no personal experience event is opinion (not forum advice).",
        "themes": ["product_friction"],
        "theme_rationale": "Slow in-app withdrawal path; the reviewer recommends paying the person outside the app.",
        "difficulty": "adversarial",
        "notes": "A range that crosses seven days must stay unclear rather than being forced into within_7 or after_7.",
    },
    {
        "id": "B17", "kind": "apple", "source_key": "S202", "external_id": "13628739437",
        "timing_category": "unclear",
        "timing_rationale": "“A day” is the free daily allowance of entries/settlements, not the duration of a settlement.",
        "evidence_type": "opinion",
        "evidence_type_rationale": "A complaint and critique of the free limits and subscription model; no personal experience event.",
        "themes": ["product_friction"],
        "theme_rationale": "Daily free limits and premium paywall are product friction.",
        "difficulty": "adversarial",
        "notes": "Contains the word “settlements” next to “a day”; still not settlement timing.",
    },
    {
        "id": "B18", "kind": "apple", "source_key": "S202", "external_id": "13341026874",
        "timing_category": "unclear",
        "timing_rationale": "“Every month” describes rent frequency and a desired recurring-expense feature; no repayment duration is stated.",
        "evidence_type": "opinion",
        "evidence_type_rationale": "Feature request and evaluation (“Few features I feel could be added”); no personal experience event.",
        "themes": ["product_friction"],
        "theme_rationale": "Missing recurring-expense support and no history view after settling are missing product functionality.",
        "difficulty": "clear",
        "notes": "Has a first-person pronoun (“I feel”) but is a feature request, not a first-hand experience event; the deterministic App Store rule is expected to over-predict first-hand here.",
    },
    {
        "id": "B19", "kind": "hn", "source_key": "S005", "external_id": "5342354",
        "timing_category": "unclear",
        "timing_rationale": "No settlement duration is stated; “more than twice a week” is how often bills are split, and “clicks a button and they're paid up” describes a product flow without a time.",
        "evidence_type": "commenter_experience",
        "evidence_type_rationale": "A generic third-person observation about housemates (“no one in the house…”, “when people are splitting bills…”); no personal experience event is reported.",
        "themes": ["social_discomfort"],
        "theme_rationale": "Getting paid back becomes “a source of tension in the house” and people do not want to “harass their friends about money”.",
        "difficulty": "adversarial",
        "notes": "“More than twice a week” is expense frequency, not a settlement cadence; the claimed app benefit is not taken as evidence of actual timing.",
    },
    {
        "id": "B20", "kind": "hn", "source_key": "S007", "external_id": "14834676",
        "timing_category": "unclear",
        "timing_rationale": "“Many nights out a week” describes how often the author goes out, not how long repayment takes.",
        "evidence_type": "first_hand_experience",
        "evidence_type_rationale": "The commenter describes their own city, roommates and nights out (“I live…”).",
        "themes": ["trust_and_accountability"],
        "theme_rationale": "Freeloaders are called out (“The only assholes are the ones who freeload often”) and Venmo is said to keep everyone in check.",
        "difficulty": "adversarial",
        "notes": "A weekly activity frequency must not be read as weekly settlement.",
    },
    {
        "id": "B21", "kind": "apple", "source_key": "S204", "external_id": "14152302505",
        "timing_category": "unclear",
        "timing_rationale": "No settlement duration is stated; “once the balance of $50 is paid” is a hypothetical illustration of the calculation error.",
        "evidence_type": "first_hand_experience",
        "evidence_type_rationale": "The reviewer reports their own trip and what they discovered about the app's calculation.",
        "themes": ["incorrect_expense_records"],
        "theme_rationale": "The reviewer argues the split calculation is mathematically wrong and “one of the parties is getting screwed”.",
        "difficulty": "clear",
        "notes": "The label records the reported miscalculation, not whether the reviewer's arithmetic is itself right.",
    },
    {
        "id": "B22", "kind": "hn", "source_key": "S005", "external_id": "5340614",
        "timing_category": "unclear",
        "timing_rationale": "“Wait for a week or x weeks” is a hypothetical, open-ended range that spans the seven-day boundary; no actual repayment is reported.",
        "evidence_type": "opinion",
        "evidence_type_rationale": "A general argument about paying friends in cash (“isn't the way to go”); “I'll /you'll wait” is hypothetical, not a reported experience.",
        "themes": ["cash_flow_constraints"],
        "theme_rationale": "Waiting to be paid is tied to not having money “this week”; the remark that friends rarely “screw friends” is reassurance, not a reliability complaint.",
        "difficulty": "adversarial",
        "notes": "Open-ended range and hypothetical scenario: must stay unclear rather than within_7 or after_7.",
    },
]


def _load_seed() -> dict:
    return json.loads(SEED.read_text(encoding="utf-8"))


def _load_hn() -> dict[str, dict]:
    data = json.loads(HN_COMMENTS.read_text(encoding="utf-8"))
    out: dict[str, dict] = {}
    for sid, comments in data.items():
        for c in comments:
            out[f"{sid}:{c['id']}"] = c
    return out


def _load_apple() -> dict[str, dict]:
    out: dict[str, dict] = {}
    for path in glob.glob(str(CACHE_DIR / "*.json")):
        try:
            data = json.loads(Path(path).read_text(encoding="utf-8"))
        except Exception:
            continue
        if not (isinstance(data, dict) and "feed" in data):
            continue
        feed = data["feed"]
        fid = feed.get("id", {}).get("label", "") if isinstance(feed.get("id"), dict) else str(feed.get("id"))
        m = re.search(r"itunes\.apple\.com/([a-z]{2})/rss/customerreviews/page=\d+/id=(\d+)/", fid)
        if not m:
            continue
        country, app_id = m.group(1), m.group(2)
        entries = feed.get("entry") or []
        if isinstance(entries, dict):
            entries = [entries]
        for entry in entries:
            rid = str(entry.get("id", {}).get("label", "")).split("/")[-1]
            if not rid.isdigit():
                continue
            out.setdefault(f"{country}:{rid}", {
                "country": country,
                "app_id": app_id,
                "title": (entry.get("title", {}) or {}).get("label", "") or "",
                "content": clean_text((entry.get("content", {}) or {}).get("label", "") or ""),
                "updated": ((entry.get("updated", {}) or {}).get("label", "") or "")[:10],
                "author": ((entry.get("author", {}) or {}).get("name", {}) or {}).get("label", "") or "",
            })
    return out


# Apple review ids are mapped explicitly to their storefront feed and source so
# provenance cannot drift (a review id must come from the same country feed).
APPLE_SOURCE_FOR_ID = {
    "14669468970": ("us", "S201"), "14443759689": ("us", "S201"), "14561015566": ("us", "S201"),
    "14541420560": ("us", "S201"), "14722606439": ("us", "S201"),
    "13628739437": ("in", "S202"), "13341026874": ("in", "S202"),
    "13801707046": ("gb", "S203"), "14832793379": ("gb", "S203"), "14158226925": ("gb", "S203"),
    "9899485596": ("us", "S204"), "14152302505": ("us", "S204"),
}


def build() -> dict:
    seed = _load_seed()
    seed_sources = {s["id"]: s for s in seed["sources"]}
    seed_keys = {
        (e["source_id"], str(e.get("external_id") or ""))
        for e in seed["evidence"]
    }
    seed_excerpts = {clean_text(e["excerpt"]) for e in seed["evidence"]}
    hn = _load_hn()
    apple = _load_apple()

    examples = []
    for spec in SPECS:
        source_meta = seed_sources[spec["source_key"]]
        if spec["kind"] == "hn":
            key = f"{spec['source_key']}:{spec['external_id']}"
            raw = hn.get(key)
            if not raw:
                raise SystemExit(f"Missing HN comment {key}")
            text = clean_text(raw["text"])
            url = f"https://news.ycombinator.com/item?id={spec['external_id']}"
            published = str(raw.get("created_at") or "")[:10]
            akey = author_key("Hacker News", raw.get("author") or "")
            platform = source_meta["platform"]
            title = source_meta["title"]
            source_type = source_meta["source_type"]
        else:
            expected = APPLE_SOURCE_FOR_ID.get(spec["external_id"])
            if not expected or expected[1] != spec["source_key"]:
                raise SystemExit(f"Apple review {spec['external_id']} mapped to the wrong source")
            raw = apple.get(f"{expected[0]}:{spec['external_id']}")
            if not raw:
                raise SystemExit(f"Missing Apple review {expected[0]}:{spec['external_id']} from the {expected[0]} feed")
            text = clean_text(raw["content"])
            url = source_meta["url"]
            published = raw.get("updated") or ""
            akey = author_key(source_meta["platform"], raw.get("author") or "")
            platform = source_meta["platform"]
            title = source_meta["title"]
            source_type = source_meta["source_type"]

        if (spec["source_key"], spec["external_id"]) in seed_keys:
            raise SystemExit(f"{spec['id']} overlaps the seed corpus ({spec['source_key']}:{spec['external_id']})")
        if text in seed_excerpts:
            raise SystemExit(f"{spec['id']} duplicates a seed excerpt")

        examples.append({
            "id": spec["id"],
            "source": {
                "source_key": spec["source_key"],
                "url": url,
                "platform": platform,
                "title": title,
                "source_type": source_type,
                "published_date": published,
            },
            "external_id": spec["external_id"],
            "author_key": akey,
            "text": text,
            "human_labels": {
                "timing_category": spec["timing_category"],
                "timing_rationale": spec["timing_rationale"],
                "evidence_type": spec["evidence_type"],
                "evidence_type_rationale": spec["evidence_type_rationale"],
                "themes": list(spec["themes"]),
                "theme_rationale": spec["theme_rationale"],
                "difficulty": spec.get("difficulty", "clear"),
                "notes": spec.get("notes", ""),
            },
        })

    return {
        "metadata": {
            "title": "Held-out human-labelled benchmark",
            "version": "1.0",
            "built_at": utc_now(),
            "label_source": "author_labels",
            "labeler": "Study author (single labeler). Replace with independent multi-annotator labels and adjudication before production use.",
            "description": (
                "22 real public comments and app-store reviews held out from the seed corpus. "
                "Each item has human labels for settlement timing, evidence type and behavioural themes, "
                "plus a rationale and a difficulty tag. A convenience sample, not a representative test set."
            ),
            "held_out": True,
            "timing_definition": "fast=0-1 days; within_7=2-7 days inclusive; after_7=8+ days; periodic=intentional recurring rhythm; unclear=no duration, range crossing 7 days, or timing about something else.",
            "label_notes": [
                "Timing labels describe what the text states; they never assume a cause or unwillingness to pay.",
                "Payout, refund and withdrawal delays are classified by the delay itself, without claiming a debtor was late.",
                "Theme labels are multi-label and may be empty when no problem theme is stated.",
                "App-store reviews that report the reviewer's own use are labelled first_hand_experience; feature requests, warnings and general complaints without a personal experience event are opinion (forum advice is labelled advice).",
                "Revision note: B16 was first drafted as advice and corrected to opinion so that the app-store convention is applied consistently. The benchmark was inspected during analyzer development; post-fix agreement is a development result, not a pristine test score.",
            ],
            "counts": {
                "examples": len(examples),
                "by_timing": dict(Counter(e["human_labels"]["timing_category"] for e in examples)),
                "by_evidence_type": dict(Counter(e["human_labels"]["evidence_type"] for e in examples)),
                "by_difficulty": dict(Counter(e["human_labels"]["difficulty"] for e in examples)),
            },
        },
        "examples": examples,
    }


def main() -> int:
    payload = build()
    OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    counts = payload["metadata"]["counts"]
    print(f"Wrote {OUT} — {counts['examples']} examples")
    print(f"Timing:   {counts['by_timing']}")
    print(f"Evidence: {counts['by_evidence_type']}")
    print(f"Difficulty: {counts['by_difficulty']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

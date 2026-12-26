"""Collect and build a public, India-focused research corpus for the shared-expense study.

This script is deliberately separate from ``scripts/build_seed.py`` and from the
shipped demo database.  It gathers *new* public evidence from:

* Apple App Store India review RSS feeds (Splitwise, Google Pay, PhonePe)
* Google Play India review pages (public batchexecute endpoint)
* Public YouTube video comments (public innermost/next endpoint)
* Public Reddit threads, captured from the logged-out public web page
* Indian news, personal-finance and product blogs / articles

It then applies a transparent relevance screen, removes direct identifiers, and
writes:

    data/research_corpus.json
    data/research_corpus.csv
    data/research_manifest.json
    data/research_cache/...

Commands (run from the project root):

    py scripts/collect_research.py reviews
    py scripts/collect_research.py youtube
    py scripts/collect_research.py articles
    py scripts/collect_research.py build

Use ``--refresh`` with a collector command to ignore its on-disk cache.

No usernames, avatars, emails, phone numbers or UPI IDs are written to the
final corpus.  Public text is stored verbatim except for PII redaction; a
``redacted`` flag records where redaction happened.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import html
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from engine.utils import author_key, clean_text, today  # noqa: E402

DATA = ROOT / "data"
CACHE = DATA / "research_cache"
REDDIT_DIR = CACHE / "reddit"
OUT_JSON = DATA / "research_corpus.json"
OUT_CSV = DATA / "research_corpus.csv"
OUT_MANIFEST = DATA / "research_manifest.json"

UA = "SharedExpenseResearch/0.2 (public India shared-expense research corpus)"
BROWSER_UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/126.0 Safari/537.36"
)
COLLECTED_AT = today()


# ---------------------------------------------------------------------------
# Apps / products
# ---------------------------------------------------------------------------

APPLE_APPS = {
    "splitwise": {
        "name": "Splitwise",
        "app_id": "458023433",
        "store_url": "https://apps.apple.com/in/app/splitwise/id458023433",
    },
    "gpay": {
        "name": "Google Pay",
        "app_id": "1193357041",
        "store_url": "https://apps.apple.com/in/app/google-pay-upi-cards-loans/id1193357041",
    },
    "phonepe": {
        "name": "PhonePe",
        "app_id": "1170055821",
        "store_url": "https://apps.apple.com/in/app/phonepe-upi-payment-recharge/id1170055821",
    },
}

PLAY_APPS = {
    "splitwise": {
        "name": "Splitwise",
        "package": "com.Splitwise.SplitwiseMobile",
    },
    "gpay": {
        "name": "Google Pay",
        "package": "com.google.android.apps.nbu.paisa.user",
    },
    "phonepe": {
        "name": "PhonePe",
        "package": "com.phonepe.app",
    },
}

PLAY_MAX_PAGES = 5          # 5 x 200 = up to 1,000 reviews per sort / product
APPLE_PAGES = 10            # Apple's public RSS feeds cap at 10 pages of 50
YOUTUBE_MAX_PAGES = 6       # per video, top-level comments


# ---------------------------------------------------------------------------
# YouTube sources (purposeful selection from India-targeted searches)
# ---------------------------------------------------------------------------

YOUTUBE_VIDEOS = [
    {"id": "wX2gYhY8bVw", "product": "general", "reason": "Roommate expense splitting explainer"},
    {"id": "ZC2sZ1oBtEY", "product": "general", "reason": "Splitting bills with roommates without ruining friendship"},
    {"id": "WE9jI_GF6sc", "product": "general", "reason": "Hindi short on splitting expenses with roommates (PG FinTrack)"},
    {"id": "WHi__Fjxo1A", "product": "splitwise", "reason": "Splitwise app review 2025"},
    {"id": "SWrJIf7cXYk", "product": "splitwise", "reason": "Splitwise Hindi tutorial, 32k+ views"},
    {"id": "DKJ4aqhz_Rw", "product": "splitwise", "reason": "Using Splitwise for travel expenses with friends, 81k+ views"},
    {"id": "q199NnPCChk", "product": "general", "reason": "Group shared-expense calculator explainer"},
    {"id": "YcRVbJds9os", "product": "phonepe", "reason": "What is Split Expenses in PhonePe, 64k+ views"},
    {"id": "Bm5P2BPkgMI", "product": "phonepe", "reason": "How to deactivate a PhonePe split group, 48k+ views"},
    {"id": "5qfdJfKO558", "product": "phonepe", "reason": "How to delete a PhonePe split group, 24k+ views"},
    {"id": "IS6wbztZrjA", "product": "phonepe", "reason": "PhonePe split bills Telugu tutorial, 21k+ views"},
    {"id": "-HbZg76ZIPU", "product": "phonepe", "reason": "How to split expenses on PhonePe"},
    {"id": "1AdYCGlsKx8", "product": "phonepe", "reason": "PhonePe split group setup tutorial"},
    {"id": "yOi8euKT8UA", "product": "gpay", "reason": "Google Pay split bills tutorial, 83k+ views"},
    {"id": "qfs0coHxm6I", "product": "gpay", "reason": "Google Pay payment/group tutorial, 26k+ views"},
    {"id": "xyIsm_g1_ME", "product": "gpay", "reason": "Google Pay split payment Hindi tutorial, 16k+ views"},
    {"id": "iSmgpmQvMVw", "product": "gpay", "reason": "Google Pay split payment group tutorial"},
    {"id": "w7ulGBcJVEw", "product": "general", "reason": "Is splitting expenses 50/50 with your partner fair?"},
    {"id": "r6SsFS8OtcM", "product": "general", "reason": "Group expense splitting app demo for trips/groups"},
    {"id": "PxtJdu2N_aQ", "product": "general", "reason": "Splitwise-alternative tutorial for splitting with friends"},
]


# ---------------------------------------------------------------------------
# Indian articles / blogs (secondary context, not first-hand user evidence)
# ---------------------------------------------------------------------------

ARTICLES = [
    {
        "url": "https://www.livemint.com/mint-lounge/business-of-life/splitwise-app-expense-tracking-sharing-india-competitors-11742293866967.html",
        "title": "Splitwise dominates its category, but a few Indian founders want to disrupt it",
        "platform": "Mint (Livemint)",
        "published_date": "2025-03-19",
        "source_type": "news_article",
        "notes": "Indian business journalism with reported interviews of Splitwise users; secondary reporting, not an independent user study.",
    },
    {
        "url": "https://indianexpress.com/article/technology/tech-news-technology/best-apps-for-splitting-bills-friends-9026400/",
        "title": "Splitting bills made easy: 4 apps to help you do the math",
        "platform": "The Indian Express",
        "published_date": "2023-11-14",
        "source_type": "news_article",
        "notes": "Indian technology press overview of bill-splitting apps; secondary commentary.",
    },
    {
        "url": "https://tricount.com/en-in/blog/how-do-you-split-travel-expenses-with-friends-in-india-goa-manali-jaipur",
        "title": "How do you split travel expenses with friends in India? (Goa, Manali, Jaipur)",
        "platform": "Tricount India Blog",
        "published_date": "2025-09-25",
        "source_type": "product_blog",
        "notes": "Competitor product blog (Tricount); useful for described workflows, commercially interested.",
    },
    {
        "url": "https://thehisaab.com/blog/how-to-split-trip-expenses-friends",
        "title": "How to Split Trip Expenses with Friends (India 2026 Guide)",
        "platform": "The Hisaab Blog",
        "published_date": "2026-05-01",
        "source_type": "product_blog",
        "notes": "Product blog (The Hisaab); describes trip-splitting patterns and promotes its app.",
    },
    {
        "url": "https://tripsynk.in/blog/settle-group-trip-expenses-upi",
        "title": "How to Settle Group Trip Expenses Over UPI",
        "platform": "TripSynk Blog",
        "published_date": "2026-09-02",
        "source_type": "product_blog",
        "notes": "Product blog (TripSynk); behavioural explanation of why trip balances stay open; commercially interested.",
    },
    {
        "url": "https://www.kuberos.in/learn/split-flat-expenses-flatmates",
        "title": "Splitting Flat Expenses With Flatmates by UPI",
        "platform": "Kubear Learn",
        "published_date": "2026-11-30",
        "source_type": "product_blog",
        "notes": "Product blog (Kubear); worked flat-share examples and monthly UPI settle-up workflow.",
    },
    {
        "url": "https://www.pennywiseai.app/blog/split-bills-flatmates-upi",
        "title": "How to Split Bills With Flatmates on UPI (2026 Guide)",
        "platform": "PennyWise AI Blog",
        "published_date": "2026-10-26",
        "source_type": "product_blog",
        "notes": "Product blog (PennyWise AI); flatmate UPI workflow and social friction; commercially interested.",
    },
    {
        "url": "https://lekhhaa.com/blog/how-to-split-rent-and-bills-with-roommates-india",
        "title": "How to Split Rent and Bills With Roommates in India (2026 Guide)",
        "platform": "Lekhhaa Blog",
        "published_date": "2026-06-15",
        "source_type": "product_blog",
        "notes": "Product blog (Lekhhaa); Indian metro rent/bill split guidance; commercially interested.",
    },
    {
        "url": "https://www.useaviary.com/blog/split-expenses-with-flatmates",
        "title": "How to Split Expenses With Flatmates in India (Without the Fights)",
        "platform": "Aviary Blog",
        "published_date": "2026-11-02",
        "source_type": "product_blog",
        "notes": "Product blog (Aviary); shared-kitty vs settle-up models, budget treatment of fronted bills.",
    },
    {
        "url": "https://coupl.money/blog/upi-budgeting-couples-india",
        "title": "UPI Tips for Indian Couples: How to Budget and Track Shared Spending",
        "platform": "Coupl Blog",
        "published_date": "2026-05-10",
        "source_type": "product_blog",
        "notes": "Product blog (Coupl); couples' UPI transfer loops and shared-wallet suggestion; commercially interested.",
    },
    {
        "url": "https://niptao.app/en/blog/couple-expense-split-india-2026",
        "title": "Couple Expense Split India 2026: 50/50 vs Income-Proportional vs His-Hers-Ours",
        "platform": "Niptao Blog",
        "published_date": "2026-05-09",
        "source_type": "product_blog",
        "notes": "Product blog (Niptao); couple split models and settlement patterns; commercially interested.",
    },
    {
        "url": "https://getsplitify.com/expense-tracker-for-couples",
        "title": "How Couples Should Split Expenses in India",
        "platform": "Splitify Blog",
        "published_date": "2026-08-26",
        "source_type": "product_blog",
        "notes": "Product blog (Splitify); couple tracking failure pattern and monthly ritual; commercially interested.",
    },
    {
        "url": "https://qubera.club/blog/best-expense-splitting-app-india-upi",
        "title": "Best Bill Splitting Apps in India With UPI (2026)",
        "platform": "Qubera Blog",
        "published_date": "2026-09-19",
        "source_type": "product_blog",
        "notes": "Product blog (Qubera); compares Splitwise manual settle-up with UPI-native tools; commercially interested.",
    },
    {
        "url": "https://www.myfolios.in/blog/how-to-split-expenses-as-a-couple",
        "title": "How to Split Expenses as a Couple Without Fighting",
        "platform": "Myfolios Blog",
        "published_date": "2026-11-08",
        "source_type": "product_blog",
        "notes": "Product blog (Myfolios); couples' shared-expense categories and monthly check.",
    },
]


# ---------------------------------------------------------------------------
# Text cleanliness, PII redaction and transparent relevance screening
# ---------------------------------------------------------------------------

EMAIL_RE = re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.I)
UPI_RE = re.compile(
    r"\b[A-Z0-9._-]{2,}@(?:okaxis|oksbi|okicici|okhdfcbank|ybl|paytm|apl|ibl|axl|upi|okbizaxis|airtel|jio|fbl|idfcbank|kotak|barodampay|unionbank|cnrb|sbi)\b",
    re.I,
)
PHONE_RE = re.compile(r"(?<!\d)(?:\+?91[\s-]?)?[6-9]\d{9}(?!\d)")

CORE_RE = re.compile(
    r"""(?ix)
    \bsplit(?:wise|ting|s|ted)?\b
    | \bsettle(?:\s*up|d|s|ment)?\b
    | \bsettling\b
    | \bowe[sd]?\b | \bowing\b
    | \b(?:roommate|roommates|roomie|roomies|flatmate|flatmates|housemate|housemates)\b
    | \b(?:udhar|hisaab|hisab|kharcha|kharch|chukta|vasool)\b
    | \b(?:paise|paisa|rupay|rupees?)\s+(?:wapas|vasool|dene|lene|dena|lena|bhej|bhejo)\b
    | \bshared\s+(?:expenses?|bills?|costs?|rent|flat|apartment|household|trip|wallet|kitty)\b
    | \b(?:group|shared|joint)\s+(?:expenses?|balances?|bills?|costs?|spending|fund|kitty)\b
    | \bexpenses?\s+(?:with|among|between|for)\s+(?:friends?|roommates?|flatmates?|group|trip|couple|partner)\b
    | \b(?:trip|travel|vacation|goa|manali|hostel|pg)\s+(?:expenses?|costs?|budget|money|split|settle|settlement)\b
    | \b(?:split|expense|bill)\s*(?:karna|karo|kya|kaise|ka|kar|krna|kro)\b
    | \b(?:group\s+me(?:in)?)\s+(?:paisa|paise|split|hisab|hisaab)\b
    | स्प्लिट | हिसाब | उधार | खर्च | पैसे\s*(?:वापस|देने|लेना|लौटा) | वापस\s*(?:कर|दे|करो|दो) | सैटल
    | \bsettle\s+(?:the|my|our|all|his|her|their|amount|bill|balance|debt|dues|with|between|up)\b
    | \bsplit\s+(?:it|the\s+(?:bill|cost|amount|expense|money|rent|fare|tab)|between|among|with)\b
    | \bexpense[- ]splitting\b
    | \bbill[- ]splitting\b
    """
)

# Splitwise reviews about logging friction are adjacent evidence even when the
# review does not explicitly describe a settlement.  This screen is NOT applied
# to Google Pay / PhonePe reviews, where unrelated UPI complaints are excluded.
SPLITWISE_ADJACENT_RE = re.compile(
    r"""(?ix)
    \b(?:expense|expenses|receipt|receipts|group|groups|balance|balances|paywall|subscription|
    subscribe|free\s+(?:version|plan|tier)|pro\s+(?:version|plan)|daily\s+limit|entry\s+limit|
    limit(?:s|ed)?|add\s+(?:an?\s+)?expense|adding\s+expenses|notification|notifications|
    simplif(?:y|ies)|recurring|trip|travel|scan(?:ning)?)\b
    """
)

# Google Pay / PhonePe are general UPI apps, so the broad CORE_RE pulls in
# unrelated complaints ("settle this internally", "bill payment failed",
# "split payment request" in a non-group context).  For app reviews of these
# products require an explicit group/split-expense phrase instead.
UPI_SPLIT_RE = re.compile(
    r"""(?ix)
    \bsplit\s*(?:bill|bills|expense|expenses|payment|payments|group|groups|money|amount|cost|costs|fare|rent|it|the\s+(?:bill|amount|cost|expense|money|rent))\b
    | \bsplit\s+with\b | \bsplit\s+among\b | \bsplit\s+between\b
    | \bsplits?\b[^.\n]{0,40}\b(?:group|friend|friends|roommate|roommates|flatmate|flatmates|trip|people|members)\b
    | \b(?:group|friends?|roommates?|flatmates?|trip|members?)\b[^.\n]{0,40}\bsplit
    | \bsplitwise\b
    | \b(?:pending|unpaid|outstanding)\s+split
   """
)

PRODUCT_MENTION_PATTERNS = {
    "splitwise": re.compile(r"\bsplit\s*wise\b|\bsplitwise\b", re.I),
    "phonepe": re.compile(r"\bphone\s*pe\b|\bphonepe\b", re.I),
    "gpay": re.compile(r"\bgoogle\s*pay\b|\bg\s*pay\b|\bgpay\b", re.I),
    "paytm": re.compile(r"\bpaytm\b", re.I),
}
for _pat in PRODUCT_MENTION_PATTERNS.values():
    _pat = _pat  # keep linters quiet; patterns are compiled constants

GENERIC_BOILERPLATE_RE = re.compile(
    r"(?i)^(?:subscribe|sign up|share this|related articles?|read more|advertisement|"
    r"follow us|download the app|copyright|all rights reserved|also read|trending)"
)


def clean_block(text: str | None) -> str:
    text = (text or "").replace("\u00a0", " ").replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def redact_pii(text: str) -> tuple[str, bool]:
    """Redact email / UPI / Indian mobile patterns; return (text, changed)."""
    changed = False

    def _sub(pattern: re.Pattern[str], replacement: str, value: str) -> str:
        nonlocal changed
        updated, n = pattern.subn(replacement, value)
        if n:
            changed = True
        return updated

    value = _sub(EMAIL_RE, "[email redacted]", text or "")
    value = _sub(UPI_RE, "[UPI ID redacted]", value)
    value = _sub(PHONE_RE, "[phone redacted]", value)
    return value, changed


SPLITWISE_NAME_RE = re.compile(r"\bsplit\s*wise\b", re.I)


def relevance_for(product: str, text: str | None, title: str | None = None, source_type: str | None = None) -> str:
    """Return 'core', 'adjacent' or 'excluded' using a transparent keyword screen.

    For Splitwise app reviews the product name itself is stripped before
    screening.  Otherwise *every* review of an app called "Splitwise" would
    match ``splitwise`` in CORE_RE, which would tell us nothing about whether
    the review actually discusses shared-expense behaviour or logging friction.

    For Google Pay / PhonePe app reviews (general UPI apps), a separate
    higher-precision group-split screen is used instead of the broad CORE_RE.
    """
    joined = f"{title or ''}\n{text or ''}"
    if source_type == "app_store_review" and product in ("gpay", "phonepe"):
        return "core" if UPI_SPLIT_RE.search(joined) else "excluded"
    screen_text = SPLITWISE_NAME_RE.sub(" ", joined) if product == "splitwise" else joined
    if CORE_RE.search(screen_text):
        return "core"
    if product == "splitwise" and SPLITWISE_ADJACENT_RE.search(screen_text):
        return "adjacent"
    return "excluded"


def products_mentioned(text: str | None) -> list[str]:
    value = text or ""
    return [name for name, pat in PRODUCT_MENTION_PATTERNS.items() if pat.search(value)]


def cache_read(path: Path) -> Any | None:
    if not path.exists():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return None


def cache_write(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def fetch_bytes(url: str, *, headers: dict[str, str] | None = None, data: bytes | None = None,
                timeout: int = 30, retries: int = 2) -> bytes:
    hdrs = {"User-Agent": UA, "Accept-Language": "en-IN,en;q=0.9"}
    if headers:
        hdrs.update(headers)
    last: Exception | None = None
    for attempt in range(retries + 1):
        try:
            req = urllib.request.Request(url, data=data, headers=hdrs)
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.read()
        except Exception as exc:  # network hiccup: retry once or twice
            last = exc
            if attempt < retries:
                time.sleep(1.0 + attempt)
    raise last  # type: ignore[misc]


# ---------------------------------------------------------------------------
# Apple App Store India review feeds
# ---------------------------------------------------------------------------

def apple_feed_url(app_id: str, sort: str, page: int) -> str:
    return (
        f"https://itunes.apple.com/in/rss/customerreviews/page={page}/"
        f"id={app_id}/sortby={sort}/json"
    )


def normalize_apple_entry(entry: dict, product: str) -> dict | None:
    rating = entry.get("im:rating", {}).get("label")
    if not rating:
        return None
    review_id = str(entry.get("id", {}).get("label", "") or "").strip()
    if not review_id:
        return None
    title = clean_text(entry.get("title", {}).get("label", ""))
    body = clean_text(entry.get("content", {}).get("label", ""))
    if len(body) < 8:
        return None
    date = (entry.get("updated", {}).get("label", "") or "")[:10]
    author = entry.get("author", {}).get("name", {}).get("label", "")
    version = entry.get("im:version", {}).get("label", "")
    return {
        "product": product,
        "store": "apple_app_store",
        "review_id": review_id,
        "rating": int(rating or 0),
        "title": title,
        "text": body,
        "published_date": date,
        "author_key": author_key("appstore-in", author or review_id),
        "app_version": version,
    }


def collect_apple(refresh: bool = False) -> None:
    out_dir = CACHE / "apple"
    for product, meta in APPLE_APPS.items():
        for sort in ("mostrecent", "mosthelpful"):
            path = out_dir / f"{product}_{sort}.json"
            if path.exists() and not refresh:
                print(f"[apple] cached {product}/{sort}")
                continue
            entries: list[dict] = []
            seen: set[str] = set()
            for page in range(1, APPLE_PAGES + 1):
                url = apple_feed_url(meta["app_id"], sort, page)
                try:
                    raw = fetch_bytes(url, headers={"Accept": "application/json"})
                    payload = json.loads(raw.decode("utf-8", errors="replace"))
                except Exception as exc:
                    print(f"[apple] {product}/{sort} page {page} failed: {exc}")
                    break
                batch = [e for e in (payload.get("feed", {}).get("entry") or []) if isinstance(e, dict) and e.get("im:rating")]
                for entry in batch:
                    item = normalize_apple_entry(entry, product)
                    if item and item["review_id"] not in seen:
                        seen.add(item["review_id"])
                        entries.append(item)
                if len(batch) < 40:
                    break
                time.sleep(0.2)
            cache_write(path, {"fetched_at": COLLECTED_AT, "product": product, "sort": sort, "entries": entries})
            print(f"[apple] {product}/{sort}: {len(entries)} reviews")
            time.sleep(0.25)


# ---------------------------------------------------------------------------
# Google Play India reviews via public batchexecute endpoint
# ---------------------------------------------------------------------------

def play_page(package: str, sort: int, token: str | None, count: int = 200) -> tuple[list[dict], str | None]:
    tok = "null" if not token else json.dumps(token)
    inner = f'[null,null,[2,{sort},[{count},null,{tok}]],["{package}",7]]'
    freq = json.dumps([[["UsvDTd", inner, None, "generic"]]], separators=(",", ":"))
    body = urllib.parse.urlencode({"f.req": freq}).encode("utf-8")
    url = (
        "https://play.google.com/_/PlayStoreUi/data/batchexecute?"
        "rpcids=UsvDTd&hl=en&gl=IN&authuser&soc-app=121&soc-platform=1&soc-device=1"
    )
    raw = fetch_bytes(
        url,
        headers={
            "User-Agent": BROWSER_UA,
            "Content-Type": "application/x-www-form-urlencoded;charset=UTF-8",
        },
        data=body,
    ).decode("utf-8", errors="replace")
    env = json.loads(raw[raw.index("["):])
    for row in env:
        if (
            isinstance(row, list)
            and len(row) > 2
            and row[0] == "wrb.fr"
            and row[1] == "UsvDTd"
            and isinstance(row[2], str)
            and row[2].startswith("[")
        ):
            data = json.loads(row[2])
            reviews = data[0] or []
            next_token = None
            if len(data) > 1 and isinstance(data[1], list) and len(data[1]) > 1:
                next_token = data[1][1]
            return reviews, next_token
    return [], None


def normalize_play_review(row: list, product: str) -> dict | None:
    if not isinstance(row, list) or len(row) < 6:
        return None
    review_id = str(row[0] or "").strip()
    if not review_id:
        return None
    author = ""
    try:
        author = row[1][0] if isinstance(row[1], list) and row[1] else ""
    except Exception:
        author = ""
    rating = row[2] if isinstance(row[2], int) else 0
    text = clean_text(row[4] if isinstance(row[4], str) else "")
    if len(text) < 8:
        return None
    ts = None
    if isinstance(row[5], list) and row[5]:
        ts = row[5][0]
    date = ""
    if isinstance(ts, (int, float)) and ts > 0:
        try:
            date = datetime.fromtimestamp(ts, tz=timezone.utc).date().isoformat()
        except Exception:
            date = ""
    helpful = row[6] if len(row) > 6 and isinstance(row[6], int) else 0
    app_version = row[10] if len(row) > 10 and isinstance(row[10], str) else ""
    return {
        "product": product,
        "store": "google_play",
        "review_id": review_id,
        "rating": int(rating or 0),
        "title": "",
        "text": text,
        "published_date": date,
        "author_key": author_key("play-in", author or review_id),
        "helpful_count": helpful,
        "app_version": app_version,
    }


def collect_play(refresh: bool = False) -> None:
    out_dir = CACHE / "play"
    for product, meta in PLAY_APPS.items():
        package = meta["package"]
        for sort_name, sort_value in (("newest", 2), ("relevant", 1)):
            path = out_dir / f"{product}_{sort_name}.json"
            if path.exists() and not refresh:
                print(f"[play] cached {product}/{sort_name}")
                continue
            entries: list[dict] = []
            seen: set[str] = set()
            token: str | None = None
            pages = 0
            for _ in range(PLAY_MAX_PAGES):
                try:
                    rows, token = play_page(package, sort_value, token, count=200)
                except Exception as exc:
                    print(f"[play] {product}/{sort_name} page {pages + 1} failed: {exc}")
                    break
                pages += 1
                if not rows:
                    break
                for row in rows:
                    item = normalize_play_review(row, product)
                    if item and item["review_id"] not in seen:
                        seen.add(item["review_id"])
                        entries.append(item)
                if not token:
                    break
                time.sleep(0.35)
            cache_write(path, {"fetched_at": COLLECTED_AT, "product": product, "sort": sort_name,
                               "pages": pages, "entries": entries})
            print(f"[play] {product}/{sort_name}: {len(entries)} reviews from {pages} pages")
            time.sleep(0.4)


# ---------------------------------------------------------------------------
# YouTube public comments
# ---------------------------------------------------------------------------

YT_JSON_RE = re.compile(r"var ytInitialData = (\{.*?\});</script>", re.S)
YT_PLAYER_RE = re.compile(r"var ytInitialPlayerResponse = (\{.*?\});</script>", re.S)
YT_KEY_RE = re.compile(r'"INNERTUBE_API_KEY":"([^"]+)"')
YT_VER_RE = re.compile(r'"INNERTUBE_CLIENT_VERSION":"([^"]+)"')


def yt_watch(video_id: str) -> tuple[dict, str, str, str | None]:
    url = f"https://www.youtube.com/watch?v={video_id}&hl=en&gl=IN"
    raw = fetch_bytes(url, headers={"User-Agent": BROWSER_UA, "Accept-Language": "en-IN,en;q=0.9"}).decode("utf-8", "replace")
    initial_match = YT_JSON_RE.search(raw)
    if not initial_match:
        raise RuntimeError(f"YouTube initial data not found for {video_id}")
    initial = json.loads(initial_match.group(1))
    meta: dict[str, Any] = {"id": video_id, "title": "", "channel": "", "views": "", "published_date": "", "duration": ""}
    player_match = YT_PLAYER_RE.search(raw)
    if player_match:
        try:
            player = json.loads(player_match.group(1))
            details = player.get("videoDetails") or {}
            micro = (player.get("microformat") or {}).get("playerMicroformatRenderer") or {}
            meta["title"] = details.get("title") or ""
            meta["channel"] = details.get("author") or ""
            meta["views"] = str(details.get("viewCount") or "")
            meta["duration"] = str(details.get("lengthSeconds") or "")
            meta["published_date"] = (micro.get("publishDate") or micro.get("uploadDate") or "")[:10]
        except Exception:
            pass
    if not meta["title"]:
        tm = re.search(r"<title>(.*?)</title>", raw, re.S)
        meta["title"] = clean_text(html.unescape(tm.group(1)).replace(" - YouTube", "")) if tm else ""
    key = YT_KEY_RE.search(raw)
    ver = YT_VER_RE.search(raw)
    if not key or not ver:
        raise RuntimeError(f"YouTube client config not found for {video_id}")
    # The comments section in the watch page's engagement panel has its own token.
    tokens: list[str] = []

    def walk(obj: Any, path: str = "") -> None:
        if isinstance(obj, dict):
            if "continuationCommand" in obj and "engagementPanels" in path and "sectionListRenderer" in path:
                tok = (obj.get("continuationCommand") or {}).get("token")
                if tok:
                    tokens.append(tok)
            for k, v in obj.items():
                walk(v, path + "/" + str(k))
        elif isinstance(obj, list):
            for i, v in enumerate(obj):
                walk(v, path + f"[{i}]")

    walk(initial)
    return meta, key.group(1), ver.group(1), (tokens[0] if tokens else None)


def yt_next(key: str, ver: str, token: str) -> dict:
    body = {
        "context": {"client": {"clientName": "WEB", "clientVersion": ver, "hl": "en", "gl": "IN"}},
        "continuation": token,
    }
    raw = fetch_bytes(
        "https://www.youtube.com/youtubei/v1/next?key=" + key + "&prettyPrint=false",
        headers={"User-Agent": BROWSER_UA, "Content-Type": "application/json", "Accept-Language": "en-IN,en;q=0.9"},
        data=json.dumps(body).encode("utf-8"),
    ).decode("utf-8", "replace")
    return json.loads(raw)


def yt_parse_page(payload: dict) -> tuple[list[dict], str | None]:
    payloads: dict[str, dict] = {}
    for mutation in ((payload.get("frameworkUpdates") or {}).get("entityBatchUpdate") or {}).get("mutations") or []:
        p = mutation.get("payload") or {}
        if "commentEntityPayload" in p:
            c = p["commentEntityPayload"]
            props = c.get("properties") or {}
            cid = props.get("commentId") or c.get("key")
            author_obj = c.get("author") if isinstance(c.get("author"), dict) else {}
            toolbar = c.get("toolbar") if isinstance(c.get("toolbar"), dict) else {}
            payloads[cid] = {
                "body": clean_block(((props.get("content") or {}).get("content") or "")),
                "author": author_obj.get("displayName", "") or "",
                "published_relative": props.get("publishedTime") if isinstance(props.get("publishedTime"), str) else "",
                "likes": toolbar.get("likeCountNotliked", "") or "",
                "replies": toolbar.get("replyCount", "") or "",
            }
    items: list[dict] = []
    next_token: str | None = None
    for endpoint in payload.get("onResponseReceivedEndpoints") or []:
        action = endpoint.get("reloadContinuationItemsCommand") or endpoint.get("appendContinuationItemsAction") or {}
        if not isinstance(action, dict):
            continue
        target = action.get("targetId") or ""
        if target and "comments-section" not in target:
            continue
        for entry in action.get("continuationItems") or []:
            if not isinstance(entry, dict):
                continue
            if "commentThreadRenderer" in entry:
                thread = entry["commentThreadRenderer"]
                cid = None
                if "commentViewModel" in thread:
                    cid = (thread["commentViewModel"].get("commentViewModel") or {}).get("commentId")
                elif "comment" in thread and isinstance(thread["comment"], dict):
                    cid = (thread["comment"].get("commentRenderer") or {}).get("commentId")
                if cid and cid in payloads:
                    items.append({"id": cid, **payloads[cid]})
            elif "continuationItemRenderer" in entry:
                tok = (((entry["continuationItemRenderer"].get("continuationEndpoint") or {})
                        .get("continuationCommand") or {}).get("token"))
                if tok:
                    next_token = tok
    return items, next_token


def collect_youtube(refresh: bool = False) -> None:
    out_dir = CACHE / "youtube"
    for spec in YOUTUBE_VIDEOS:
        vid = spec["id"]
        path = out_dir / f"{vid}.json"
        if path.exists() and not refresh:
            print(f"[youtube] cached {vid}")
            continue
        try:
            meta, key, ver, token = yt_watch(vid)
        except Exception as exc:
            cache_write(path, {"fetched_at": COLLECTED_AT, "video": {"id": vid, "error": str(exc)},
                               "comments": [], "pages": 0, "complete": False})
            print(f"[youtube] {vid} metadata failed: {exc}")
            continue
        comments: list[dict] = []
        seen: set[str] = set()
        pages = 0
        complete = True
        if not token:
            complete = False
        while token and pages < YOUTUBE_MAX_PAGES:
            try:
                page = yt_next(key, ver, token)
            except Exception as exc:
                print(f"[youtube] {vid} page {pages + 1} failed: {exc}")
                complete = False
                break
            batch, next_token = yt_parse_page(page)
            pages += 1
            for c in batch:
                if c["id"] in seen or not c.get("body"):
                    continue
                seen.add(c["id"])
                body, changed = redact_pii(c["body"])
                comments.append({
                    "id": c["id"],
                    "author_key": author_key("youtube", c.get("author") or c["id"]),
                    "text": body,
                    "redacted": changed,
                    "published_relative": c.get("published_relative", ""),
                    "likes": c.get("likes", ""),
                    "replies": c.get("replies", ""),
                })
            token = next_token
            if not batch:
                break
            time.sleep(0.45)
        if token is None:
            complete = True
        document = {
            "fetched_at": COLLECTED_AT,
            "video": {**meta, "product_hint": spec.get("product", "general"), "selection_reason": spec.get("reason", "")},
            "pages": pages,
            "complete": bool(complete),
            "comments": comments,
        }
        cache_write(path, document)
        print(f"[youtube] {vid}: {len(comments)} comments from {pages} pages ({meta.get('title', '')[:60]})")
        time.sleep(0.4)


# ---------------------------------------------------------------------------
# Article extraction
# ---------------------------------------------------------------------------

class ParagraphExtractor(HTMLParser):
    """Small stdlib extractor for visible paragraph/list/heading-ish blocks."""

    SKIP = {"script", "style", "noscript", "svg", "nav", "header", "footer", "form", "button", "aside"}
    BLOCKS = {"p", "li", "h2", "h3", "blockquote"}

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self._skip_depth = 0
        self._current: list[str] | None = None
        self._current_tag = ""
        self.blocks: list[tuple[str, str]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        tag = tag.lower()
        if tag in self.SKIP:
            self._skip_depth += 1
        elif self._skip_depth == 0 and tag in self.BLOCKS and self._current is None:
            self._current = []
            self._current_tag = tag

    def handle_endtag(self, tag: str) -> None:
        tag = tag.lower()
        if tag in self.SKIP and self._skip_depth:
            self._skip_depth -= 1
        elif self._skip_depth == 0 and self._current is not None and tag == self._current_tag:
            text = clean_block("".join(self._current))
            if text:
                self.blocks.append((self._current_tag, text))
            self._current = None
            self._current_tag = ""

    def handle_data(self, data: str) -> None:
        if self._skip_depth == 0 and self._current is not None:
            self._current.append(data)


def extract_article_paragraphs(raw_html: str) -> list[str]:
    parser = ParagraphExtractor()
    parser.feed(raw_html)
    out: list[str] = []
    seen: set[str] = set()
    for tag, text in parser.blocks:
        text = re.sub(r"\s+", " ", text).strip()
        if len(text) < 45 or len(text) > 1400:
            continue
        if GENERIC_BOILERPLATE_RE.search(text):
            continue
        key = text.lower()
        if key in seen:
            continue
        seen.add(key)
        out.append(text)
    return out


def collect_articles(refresh: bool = False) -> None:
    out_dir = CACHE / "articles"
    for idx, spec in enumerate(ARTICLES, start=1):
        path = out_dir / f"article_{idx:02d}.json"
        if path.exists() and not refresh:
            print(f"[articles] cached article_{idx:02d}")
            continue
        try:
            raw = fetch_bytes(spec["url"], headers={"User-Agent": BROWSER_UA, "Accept": "text/html,application/xhtml+xml"},
                              timeout=35).decode("utf-8", "replace")
            paragraphs = extract_article_paragraphs(raw)
            status = "ok"
        except Exception as exc:
            paragraphs = []
            status = f"fetch_error: {exc}"
        cache_write(path, {"fetched_at": COLLECTED_AT, "article": spec, "status": status, "paragraphs": paragraphs})
        print(f"[articles] article_{idx:02d}: {status}, {len(paragraphs)} paragraphs")
        time.sleep(0.5)


# ---------------------------------------------------------------------------
# Build unified corpus
# ---------------------------------------------------------------------------

def load_review_items() -> tuple[list[dict], dict]:
    items: list[dict] = []
    raw_counts: dict[str, int] = {}

    for product in APPLE_APPS:
        seen: set[str] = set()
        raw_n = 0
        for sort in ("mostrecent", "mosthelpful"):
            doc = cache_read(CACHE / "apple" / f"{product}_{sort}.json") or {}
            for e in doc.get("entries") or []:
                raw_n += 1
                if e["review_id"] in seen:
                    continue
                seen.add(e["review_id"])
                relevance = relevance_for(product, e.get("text"), e.get("title"), source_type="app_store_review")
                if relevance == "excluded":
                    continue
                text, changed = redact_pii(e["text"])
                title, title_changed = redact_pii(e.get("title") or "")
                items.append({
                    "family": "app_store_review",
                    "source_key": f"apple_{product}",
                    "external_id": e["review_id"],
                    "discussion_id": f"apple-{product}-{e['review_id']}",
                    "url": APPLE_APPS[product]["store_url"] + f"?review_id={e['review_id']}",
                    "author_key": e.get("author_key", ""),
                    "published_date": e.get("published_date", ""),
                    "rating": e.get("rating"),
                    "title": title,
                    "excerpt": text,
                    "redacted": bool(changed or title_changed),
                    "review_title": title,
                    "product_scope": product,
                    "products_mentioned": products_mentioned(f"{title}\n{text}"),
                    "source_type": "app_store_review",
                    "evidence_tier": "first_hand_public",
                    "relevance": relevance,
                    "relevance_reason": "keyword screen (shared-expense core" + ("; Splitwise logging friction adjacent" if relevance == "adjacent" else "") + ")",
                    "independent_experience": True,
                    "helpful_count": e.get("helpful_count"),
                    "app_version": e.get("app_version", ""),
                    "store": "Apple App Store (India)",
                    "country": "IN",
                })
        raw_counts[f"apple_{product}"] = raw_n

    for product in PLAY_APPS:
        seen: set[str] = set()
        raw_n = 0
        for sort_name in ("newest", "relevant"):
            doc = cache_read(CACHE / "play" / f"{product}_{sort_name}.json") or {}
            for e in doc.get("entries") or []:
                raw_n += 1
                if e["review_id"] in seen:
                    continue
                seen.add(e["review_id"])
                relevance = relevance_for(product, e.get("text"), e.get("title"), source_type="app_store_review")
                if relevance == "excluded":
                    continue
                text, changed = redact_pii(e["text"])
                items.append({
                    "family": "app_store_review",
                    "source_key": f"play_{product}",
                    "external_id": e["review_id"],
                    "discussion_id": f"play-{product}-{e['review_id']}",
                    "url": f"https://play.google.com/store/apps/details?id={PLAY_APPS[product]['package']}&hl=en_IN&gl=IN#review-{e['review_id']}",
                    "author_key": e.get("author_key", ""),
                    "published_date": e.get("published_date", ""),
                    "rating": e.get("rating"),
                    "title": "",
                    "excerpt": text,
                    "redacted": changed,
                    "review_title": "",
                    "product_scope": product,
                    "products_mentioned": products_mentioned(text),
                    "source_type": "app_store_review",
                    "evidence_tier": "first_hand_public",
                    "relevance": relevance,
                    "relevance_reason": "keyword screen (shared-expense core" + ("; Splitwise logging friction adjacent" if relevance == "adjacent" else "") + ")",
                    "independent_experience": True,
                    "helpful_count": e.get("helpful_count", 0),
                    "app_version": e.get("app_version", ""),
                    "store": "Google Play (India)",
                    "country": "IN",
                })
        raw_counts[f"play_{product}"] = raw_n
    return items, raw_counts


def load_youtube_items() -> tuple[list[dict], dict, list[dict]]:
    items: list[dict] = []
    sources: list[dict] = []
    raw_counts: dict[str, int] = {}
    for path in sorted((CACHE / "youtube").glob("*.json")):
        doc = cache_read(path) or {}
        video = doc.get("video") or {}
        vid = video.get("id") or path.stem
        raw = doc.get("comments") or []
        raw_counts[f"youtube_{vid}"] = len(raw)
        if video.get("error"):
            continue
        sources.append({
            "source_key": f"youtube_{vid}",
            "url": f"https://www.youtube.com/watch?v={vid}",
            "platform": "YouTube" + (f" — {video.get('channel')}" if video.get("channel") else ""),
            "title": video.get("title") or f"YouTube video {vid}",
            "published_date": video.get("published_date") or "",
            "source_type": "youtube_video_comments",
            "notes": (video.get("selection_reason") or "") + "; top-level public comments only; relative comment dates as shown by YouTube.",
            "family": "youtube",
        })
        for c in raw:
            body = c.get("text") or ""
            if len(body) < 20:
                continue
            relevance = relevance_for(video.get("product_hint", "general"), body)
            if relevance == "excluded":
                continue
            if relevance == "adjacent":
                relevance = "core"  # YouTube only uses core screen; product hint only affects Splitwise adjacency elsewhere
            items.append({
                "family": "youtube_comment",
                "source_key": f"youtube_{vid}",
                "external_id": c["id"],
                "discussion_id": f"youtube-{vid}",
                "url": f"https://www.youtube.com/watch?v={vid}&lc={c['id']}",
                "author_key": c.get("author_key", ""),
                "published_date": "",
                "published_relative": c.get("published_relative", ""),
                "title": "",
                "excerpt": body,
                "redacted": bool(c.get("redacted")),
                "review_title": "",
                "product_scope": video.get("product_hint", "general"),
                "products_mentioned": products_mentioned(body),
                "source_type": "youtube_comment",
                "evidence_tier": "first_hand_public",
                "relevance": "core",
                "relevance_reason": "keyword screen (shared-expense core)",
                "independent_experience": True,
                "helpful_count": c.get("likes", ""),
                "video_id": vid,
                "video_title": video.get("title", ""),
            })
    return items, raw_counts, sources


def load_article_items() -> tuple[list[dict], dict, list[dict]]:
    items: list[dict] = []
    sources: list[dict] = []
    raw_counts: dict[str, int] = {}
    for path in sorted((CACHE / "articles").glob("article_*.json")):
        doc = cache_read(path) or {}
        spec = doc.get("article") or {}
        idx = path.stem.split("_")[-1]
        raw_paras = doc.get("paragraphs") or []
        raw_counts[f"article_{idx}"] = len(raw_paras)
        if not spec:
            continue
        sources.append({
            "source_key": f"article_{idx}",
            "url": spec["url"],
            "platform": spec.get("platform", ""),
            "title": spec.get("title", ""),
            "published_date": spec.get("published_date", ""),
            "source_type": spec.get("source_type", "article"),
            "notes": spec.get("notes", "") + " Secondary source: context only, not counted as independent first-hand evidence.",
            "family": "article",
        })
        count = 0
        for i, para in enumerate(raw_paras, start=1):
            if relevance_for("general", para, spec.get("title", "")) == "excluded" and relevance_for("general", para) == "excluded":
                # a paragraph must mention a shared-expense concept in its own right
                continue
            text, changed = redact_pii(para)
            items.append({
                "family": "article",
                "source_key": f"article_{idx}",
                "external_id": f"para-{i:02d}",
                "discussion_id": f"article_{idx}-para-{i:02d}",
                "url": spec["url"],
                "author_key": "",
                "published_date": spec.get("published_date", ""),
                "title": "",
                "excerpt": text,
                "redacted": changed,
                "review_title": "",
                "product_scope": "general",
                "products_mentioned": products_mentioned(text),
                "source_type": spec.get("source_type", "article"),
                "evidence_tier": "secondary_source",
                "relevance": "core",
                "relevance_reason": "paragraph mentions shared-expense concept; secondary context",
                "independent_experience": False,
                "helpful_count": "",
                "article_title": spec.get("title", ""),
                "article_platform": spec.get("platform", ""),
            })
            count += 1
            if count >= 10:
                break
    return items, raw_counts, sources


def sanitize_reddit_cache() -> None:
    """Hash authors and redact PII in downloaded Reddit thread files in place."""
    if not REDDIT_DIR.exists():
        return
    for path in sorted(REDDIT_DIR.glob("reddit_*.json")):
        doc = cache_read(path)
        if not isinstance(doc, dict) or "post" not in doc:
            continue
        post = doc.get("post") or {}
        changed = False
        if "author" in post:
            post["author_key"] = author_key("reddit", post.get("author") or "")
            post.pop("author", None)
            changed = True
        for field in ("title", "body"):
            if isinstance(post.get(field), str):
                new_val, red = redact_pii(post[field])
                post[field] = new_val
                changed = changed or red
        for c in doc.get("comments") or []:
            if "author" in c:
                c["author_key"] = author_key("reddit", c.get("author") or "")
                c.pop("author", None)
                changed = True
            new_val, red = redact_pii(c.get("body") or "")
            c["body"] = new_val
            if red:
                c["redacted"] = True
                changed = True
        if changed:
            doc["sanitized_at"] = COLLECTED_AT
            # Preserve only captured_at / post / comments / sanitized_at
            cache_write(path, {
                "captured_at": doc.get("captured_at", ""),
                "sanitized_at": doc.get("sanitized_at", COLLECTED_AT),
                "post": post,
                "comments": doc.get("comments") or [],
            })


def load_reddit_items() -> tuple[list[dict], dict, list[dict]]:
    items: list[dict] = []
    sources: list[dict] = []
    raw_counts: dict[str, int] = {}
    for path in sorted(REDDIT_DIR.glob("reddit_*.json")):
        doc = cache_read(path) or {}
        post = doc.get("post") or {}
        if not post.get("url") and not post.get("id"):
            continue
        pid = str(post.get("id") or path.stem.replace("reddit_", ""))
        url = post.get("url") or f"https://www.reddit.com/comments/{pid}/"
        subreddit = (post.get("subreddit") or "").replace("r/", "")
        comments = doc.get("comments") or []
        raw_counts[f"reddit_{pid}"] = len(comments) + (1 if post.get("body") else 0)
        sources.append({
            "source_key": f"reddit_{pid}",
            "url": url,
            "platform": "Reddit" + (f" — r/{subreddit}" if subreddit else ""),
            "title": post.get("title") or f"Reddit thread {pid}",
            "published_date": (post.get("created") or "")[:10],
            "source_type": "forum_thread",
            "notes": (f"Public logged-out Reddit thread; {len(comments)} top-level/nested comments captured. "
                      "Author handles are irreversibly hashed."),
            "family": "reddit",
            "subreddit": subreddit,
        })
        post_text = clean_block(post.get("body") or "")
        title = clean_block(post.get("title") or "")
        if post_text or title:
            relevance = relevance_for("general", post_text, title)
            # A relevant title alone is enough for the opening post.
            if relevance == "excluded" and CORE_RE.search(title):
                relevance = "core"
            if relevance != "excluded":
                items.append({
                    "family": "reddit",
                    "source_key": f"reddit_{pid}",
                    "external_id": f"{pid}:post",
                    "discussion_id": f"reddit-{pid}",
                    "url": url,
                    "author_key": post.get("author_key", ""),
                    "published_date": (post.get("created") or "")[:10],
                    "title": title,
                    "excerpt": post_text or title,
                    "redacted": False,
                    "review_title": title,
                    "product_scope": "general",
                    "products_mentioned": products_mentioned(f"{title}\n{post_text}"),
                    "source_type": "forum_thread",
                    "evidence_tier": "first_hand_public",
                    "relevance": "core",
                    "relevance_reason": "public Reddit post; title/body passes shared-expense keyword screen",
                    "independent_experience": True,
                    "helpful_count": post.get("score", ""),
                    "subreddit": subreddit,
                    "thread_title": title,
                    "is_post": True,
                    "depth": "0",
                })
        for c in comments:
            body = clean_block(c.get("body") or "")
            if len(body) < 20:
                continue
            relevance = relevance_for("general", body)
            if relevance == "excluded":
                continue
            items.append({
                "family": "reddit",
                "source_key": f"reddit_{pid}",
                "external_id": c.get("id") or "",
                "discussion_id": f"reddit-{pid}",
                "url": c.get("permalink") or url,
                "author_key": c.get("author_key", ""),
                "published_date": (c.get("created") or "")[:10],
                "title": "",
                "excerpt": body,
                "redacted": bool(c.get("redacted")),
                "review_title": "",
                "product_scope": "general",
                "products_mentioned": products_mentioned(body),
                "source_type": "forum_comment",
                "evidence_tier": "first_hand_public",
                "relevance": "core",
                "relevance_reason": "public Reddit comment; body passes shared-expense keyword screen",
                "independent_experience": True,
                "helpful_count": c.get("score", ""),
                "subreddit": subreddit,
                "thread_title": title,
                "is_post": False,
                "depth": c.get("depth", ""),
            })
    return items, raw_counts, sources


def build_sources_and_corpus() -> None:
    sanitize_reddit_cache()

    review_items, review_raw = load_review_items()
    youtube_items, youtube_raw, youtube_sources = load_youtube_items()
    article_items, article_raw, article_sources = load_article_items()
    reddit_items, reddit_raw, reddit_sources = load_reddit_items()

    # Build the source ledger, with stable source keys.
    sources: list[dict] = []
    for product, meta in APPLE_APPS.items():
        sources.append({
            "source_key": f"apple_{product}",
            "url": meta["store_url"],
            "platform": f"Apple App Store — {meta['name']} (India)",
            "title": f"{meta['name']} — public App Store reviews (India storefront)",
            "published_date": "",
            "source_type": "app_store_review",
            "notes": (
                "Public Apple customer-review RSS, India storefront; "
                f"two sorts (most recent, most helpful), up to {APPLE_PAGES} pages of 50 each; "
                "review-level URLs use the public app listing plus Apple's review id; no reviewer handles stored."
            ),
            "family": "apple",
        })
    for product, meta in PLAY_APPS.items():
        sources.append({
            "source_key": f"play_{product}",
            "url": f"https://play.google.com/store/apps/details?id={meta['package']}&hl=en_IN&gl=IN",
            "platform": f"Google Play — {meta['name']} (India)",
            "title": f"{meta['name']} — public Google Play reviews (India)",
            "published_date": "",
            "source_type": "app_store_review",
            "notes": (
                "Public Play Store review RPC used by the logged-out web page (hl=en, gl=IN); "
                f"newest and most-relevant sorts, up to {PLAY_MAX_PAGES} pages of 200 reviews each; "
                "no reviewer handles stored."
            ),
            "family": "play",
        })
    sources.extend(youtube_sources)
    sources.extend(article_sources)
    sources.extend(reddit_sources)

    # De-duplicate source keys defensively and assign IDs in a stable order.
    family_order = {"apple": 0, "play": 1, "youtube": 2, "article": 3, "reddit": 4}
    sources.sort(key=lambda s: (family_order.get(s.get("family", ""), 9), s.get("source_key", "")))
    key_to_id: dict[str, str] = {}
    source_ledger: list[dict] = []
    for i, src in enumerate(sources, start=1):
        sid = f"RS{i:03d}"
        if src["source_key"] in key_to_id:
            continue
        key_to_id[src["source_key"]] = sid
        source_ledger.append({
            "id": sid,
            "url": src["url"],
            "platform": src["platform"],
            "title": src["title"],
            "published_date": src.get("published_date", ""),
            "source_type": src.get("source_type", ""),
            "country_scope": "India",
            "collected_at": COLLECTED_AT,
            "notes": src.get("notes", ""),
            "source_key": src["source_key"],
        })

    all_items = review_items + youtube_items + article_items + reddit_items
    # Product scope for non-product-specific sources: infer only when unambiguous.
    for item in all_items:
        if item["family"] in ("app_store_review",):
            continue
        mentioned = item.get("products_mentioned") or []
        specific = [p for p in mentioned if p in ("splitwise", "phonepe", "gpay")]
        if len(specific) == 1:
            item["product_scope"] = specific[0]
        elif len(specific) > 1:
            item["product_scope"] = "multi_product"
        else:
            item["product_scope"] = "product_agnostic"

    # Stable item order: source type, then source key, then external id.
    all_items.sort(key=lambda x: (x.get("source_key", ""), str(x.get("published_date") or ""), str(x.get("external_id") or "")))
    evidence: list[dict] = []
    seen_ids: set[str] = set()
    for item in all_items:
        sid = key_to_id.get(item["source_key"])
        if not sid:
            continue
        # Content-derived, stable IDs: re-running build (or adding/removing other
        # items) never renumbers existing evidence, so citations in findings and
        # the evidence log stay valid across rebuilds.
        identity = "|".join([
            str(item.get("family") or ""),
            str(item.get("source_key") or ""),
            str(item.get("external_id") or ""),
            str(item.get("discussion_id") or ""),
            str(item.get("excerpt") or "")[:120],
        ])
        digest = hashlib.sha1(identity.encode("utf-8")).hexdigest()[:8]
        eid = f"RE-{digest}"
        suffix = 1
        while eid in seen_ids:
            suffix += 1
            eid = f"RE-{digest}-{suffix}"
        seen_ids.add(eid)
        rec = {
            "id": eid,
            **{k: v for k, v in item.items() if k != "source_key"},
            "source_id": sid,
        }
        evidence.append(rec)

    # Summary counts
    def count_by(key: str) -> dict[str, int]:
        out: dict[str, int] = {}
        for e in evidence:
            k = str(e.get(key) or "")
            out[k] = out.get(k, 0) + 1
        return dict(sorted(out.items(), key=lambda kv: (-kv[1], kv[0])))

    raw_counts = {**review_raw, **youtube_raw, **article_raw, **reddit_raw}
    raw_total = sum(raw_counts.values())
    dates = sorted([e.get("published_date") for e in evidence if e.get("published_date")])
    metadata = {
        "title": "India shared-expense public research corpus",
        "built_at": COLLECTED_AT,
        "description": (
            "Public, India-focused research corpus about how people record, split, track and settle shared expenses. "
            "A convenience/purposeful sample of public reviews, comments, threads and secondary articles; not representative of any market."
        ),
        "method": (
            "Apple App Store India review RSS; Google Play India public review pages (newest and most relevant); "
            "YouTube public top-level comments on purposefully selected India-relevant videos; public logged-out Reddit threads "
            "discovered through Google search and captured as rendered public pages; Indian news/blog articles fetched from public URLs."
        ),
        "access_notes": [
            "No logged-in pages, private communities, or app-internal data were used.",
            "Reddit's unauthenticated JSON/API endpoints returned 403/login from this network; public thread pages were read in a logged-out browser session. Discovery used public Google search results.",
            "Reddit and YouTube full comment sets are not guaranteed: Reddit loads only rendered comments; YouTube yields top-level comments, sometimes fewer than displayed or disabled by uploader.",
            "All public text is verbatim after PII redaction; HTML entities/whitespace normalised.",
            "Author handles are irreversibly hashed with engine.utils.author_key; no raw handles or avatars are stored.",
            "Apple/Play review dates are UTC dates derived from the public timestamp; YouTube comment dates are only relative labels shown publicly.",
        ],
        "screening": {
            "core": "Keyword screen for explicit shared-expense concepts: split/splitting, Splitwise, settle/settlement, owe/owed, roommates/flatmates, shared expenses/bills, group expense, trips, plus common Hinglish/Hindi terms. The Splitwise product name is stripped from Splitwise reviews before screening.",
            "adjacent": "Only for Splitwise app reviews: logging friction (expense/group/receipt/paywall/subscription/limit/notification/simplify/recurring) is kept as adjacent evidence.",
            "upi_app_reviews": "Google Pay and PhonePe are general UPI apps, so their app reviews use a separate higher-precision group-split screen (split bill/expense/group/payment, split with/among, pending split, Splitwise) instead of the broad core screen.",
            "excluded": "Generic product reviews (e.g. unrelated UPI/KYC/cashback/UI complaints) and social comments that do not mention a shared-expense concept.",
            "warning": "Keyword screening is imperfect; relevance has NOT been hand-verified for every included item. Reddit/YouTube/article items use a high-recall screen and include some off-topic false positives. Read the corpus and re-screen before quantitative claims.",
        },
        "cautions": [
            "Public online voices are self-selected and heavily skew toward complaints and strongly felt experiences.",
            "App-store review feeds are recent/helpful windows, not random or historical samples.",
            "Product blogs and news articles are secondary sources and commercially interested; they are flagged evidence_tier=secondary_source and are not first-hand respondent evidence.",
            "Silent settlements and people who never post are not observable here; primary research is needed for true settlement rates and non-posting behaviour.",
            "Petitions/products are not endorsed; inclusion in the corpus is not verification of factual claims.",
        ],
        "raw_counts": {
            "total_fetched_items": raw_total,
            "by_source_key": raw_counts,
            "note": "Raw counts include items excluded by the relevance screen, duplicates across sorts, and short comments skipped during normalisation. See research_manifest.json for included counts.",
        },
        "included_counts": {
            "total_evidence": len(evidence),
            "total_sources": len(source_ledger),
            "contributing_sources": len({e["source_id"] for e in evidence}),
            "by_source_type": count_by("source_type"),
            "by_evidence_tier": count_by("evidence_tier"),
            "by_product_scope": count_by("product_scope"),
            "by_family": count_by("family"),
            "by_relevance": count_by("relevance"),
            "by_store": count_by("store"),
        },
        "date_range_included": {"min": dates[0] if dates else "", "max": dates[-1] if dates else ""},
    }
    corpus = {"metadata": metadata, "sources": source_ledger, "evidence": evidence}
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(corpus, ensure_ascii=False, indent=2), encoding="utf-8")

    # Flat CSV for human inspection / Excel
    fields = [
        "id", "source_id", "source_type", "evidence_tier", "family", "product_scope", "products_mentioned",
        "published_date", "published_relative", "rating", "helpful_count", "url", "title", "thread_title",
        "article_title", "article_platform", "excerpt", "relevance", "author_key", "discussion_id", "external_id",
        "redacted", "store", "subreddit", "depth", "video_id",
    ]
    with OUT_CSV.open("w", encoding="utf-8-sig", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        for e in evidence:
            row = dict(e)
            if isinstance(row.get("products_mentioned"), list):
                row["products_mentioned"] = ", ".join(row["products_mentioned"])
            writer.writerow(row)

    manifest = {
        "built_at": COLLECTED_AT,
        "corpus_file": str(OUT_JSON.relative_to(ROOT)).replace("\\", "/"),
        "csv_file": str(OUT_CSV.relative_to(ROOT)).replace("\\", "/"),
        "raw_fetched_items": raw_total,
        "included_evidence": len(evidence),
        "included_sources": len(source_ledger),
        "raw_by_source_key": raw_counts,
        "included": metadata["included_counts"],
        "date_range_included": metadata["date_range_included"],
        "sources_by_family": {},
    }
    for s in source_ledger:
        fam = s["source_key"].split("_", 1)[0]
        manifest["sources_by_family"][fam] = manifest["sources_by_family"].get(fam, 0) + 1
    cache_write(OUT_MANIFEST, manifest)
    print(f"Wrote {OUT_JSON.relative_to(ROOT)}: {len(source_ledger)} sources, {len(evidence)} evidence items (from {raw_total} raw items fetched)")
    print("Included by source type:", metadata["included_counts"]["by_source_type"])
    print("Included by tier:", metadata["included_counts"]["by_evidence_tier"])


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["reviews", "youtube", "articles", "build", "all"])
    parser.add_argument("--refresh", action="store_true", help="Ignore cached pages and re-fetch")
    args = parser.parse_args()

    CACHE.mkdir(parents=True, exist_ok=True)
    if args.command in ("reviews", "all"):
        collect_apple(refresh=args.refresh)
        collect_play(refresh=args.refresh)
    if args.command in ("youtube", "all"):
        collect_youtube(refresh=args.refresh)
    if args.command in ("articles", "all"):
        collect_articles(refresh=args.refresh)
    if args.command in ("build", "all"):
        build_sources_and_corpus()


if __name__ == "__main__":
    main()

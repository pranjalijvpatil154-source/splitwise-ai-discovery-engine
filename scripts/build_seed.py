"""Build data/seed_corpus.json from public sources.

Run at development time only:  py scripts/build_seed.py
Runtime never needs network access for the seed corpus.

Hacker News comment text comes from the public Algolia HN API.
App Store review text comes from Apple's public customer-review RSS feeds.
Reddit / documentation / secondary-research excerpts were captured from public
search results and public pages; each is stored verbatim with its URL.
No usernames are written to the seed (they are irreversibly hashed).
"""

from __future__ import annotations

import hashlib
import html
import json
import re
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from engine.utils import author_key, clean_text, norm_text, today

OUT = ROOT / "data" / "seed_corpus.json"
CACHE_DIR = ROOT / "data" / "_fetch_cache"
FORCE_REFRESH = "--refresh" in sys.argv

UA = "SharedExpenseDiscoveryEngine/0.1 (public research seed builder)"


def _cache_path(url: str) -> Path:
    return CACHE_DIR / (hashlib.sha256(url.encode("utf-8")).hexdigest()[:24] + ".json")


def fetch_json(url: str):
    """Fetch JSON with an on-disk cache so rebuilds are fast and deterministic."""
    path = _cache_path(url)
    if not FORCE_REFRESH and path.exists():
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            pass
    last_error: Exception | None = None
    for _ in range(2):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=20) as resp:
                data = json.loads(resp.read().decode("utf-8", errors="replace"))
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
            return data
        except Exception as exc:  # network hiccup: retry once, then fall back to cache
            last_error = exc
            time.sleep(1.0)
    if path.exists():
        return json.loads(path.read_text(encoding="utf-8"))
    raise last_error  # type: ignore[misc]


def strip_html(raw: str) -> str:
    raw = re.sub(r"<br\s*/?>", "\n", raw or "", flags=re.I)
    raw = re.sub(r"</p\s*>", "\n", raw, flags=re.I)
    raw = re.sub(r"<[^>]+>", " ", raw)
    return clean_text(html.unescape(raw))


def trim_after(text: str, marker: str) -> str:
    idx = text.find(marker)
    return text[: idx + len(marker)] if idx >= 0 else text


# ---------------------------------------------------------------------------
# Sources
# ---------------------------------------------------------------------------

SOURCES = [
    {"id": "S001", "url": "https://news.ycombinator.com/item?id=9785083", "platform": "Hacker News", "title": "Ask HN: How do you get people to pay you back? Tools?", "published_date": "2015-06-26", "source_type": "forum_thread", "notes": "Public discussion with multiple distinct first-hand workplace, roommate and friend-group experiences."},
    {"id": "S002", "url": "https://news.ycombinator.com/item?id=20755844", "platform": "Hacker News", "title": "Show HN: IOU – Split shared expenses", "published_date": "2019-08-21", "source_type": "forum_thread", "notes": "Comments on a shared-expense app launch; includes travel, couples, roommates and product-friction accounts."},
    {"id": "S003", "url": "https://news.ycombinator.com/item?id=14425403", "platform": "Hacker News", "title": "Show HN: Ledger – Know whose turn it is to pay", "published_date": "2017-05-26", "source_type": "forum_thread", "notes": "Founder account; potential promotional bias, treated as first-hand but not independent research."},
    {"id": "S004", "url": "https://news.ycombinator.com/item?id=46264491", "platform": "Hacker News", "title": "Ask HN: What Are You Working On? (December 2025)", "published_date": "2025-12-15", "source_type": "forum_thread", "notes": "Family-expense spreadsheet account in a general work thread."},
    {"id": "S005", "url": "https://news.ycombinator.com/item?id=5339688", "platform": "Hacker News", "title": "GroupMe: Split the Bill", "published_date": "2013-03-07", "source_type": "forum_thread", "notes": "Housemate payment behaviours and debate about cash versus apps."},
    {"id": "S006", "url": "https://news.ycombinator.com/item?id=7666501", "platform": "Hacker News", "title": "Divide Your Rent Fairly", "published_date": "2014-04-29", "source_type": "forum_thread", "notes": "Includes a Splitwise co-founder comment (product documentation) plus user concerns about debt simplification and trust."},
    {"id": "S007", "url": "https://news.ycombinator.com/item?id=14833269", "platform": "Hacker News", "title": "Thanks to Venmo, We Now All Know How Cheap Our Friends Are", "published_date": "2017-07-23", "source_type": "forum_thread", "notes": "Payment-app habits, including India-specific Paytm/Splitwise context."},
    {"id": "S008", "url": "https://news.ycombinator.com/item?id=22127845", "platform": "Hacker News", "title": "What happened to Mint?", "published_date": "2020-01-23", "source_type": "forum_thread", "notes": "Splitwise used for group parties; end-of-event settlement."},
    {"id": "S009", "url": "https://news.ycombinator.com/item?id=462259", "platform": "Hacker News", "title": "The most effective debt collecting email I ever wrote", "published_date": "2009-02-02", "source_type": "forum_thread", "notes": "Comment about small charges, forgetting and non-malicious non-payment."},
    {"id": "S010", "url": "https://news.ycombinator.com/item?id=829502", "platform": "Hacker News", "title": "The Next Generation Bends Over", "published_date": "2009-09-18", "source_type": "forum_thread", "notes": "Comment distinguishing a month's rent (amount) from a month (duration)."},
    {"id": "S101", "url": "https://www.reddit.com/r/AskIndia/comments/1g8msmf/few_friends_havent_paid_and_cleared_their/", "platform": "Reddit · r/AskIndia", "title": "Few friends haven't paid and cleared their Splitwise for a while. How to politely get the money back without hurting them?", "published_date": "2024-10-21", "source_type": "forum_thread", "notes": "Public thread; excerpts captured from public search results. Multiple commenters in one discussion, so default counting is by discussion unless distinct first-hand experience is established."},
    {"id": "S102", "url": "https://www.reddit.com/r/ynab/comments/oga0dp/venmosplitwise_transactions_driving_me_crazy/", "platform": "Reddit · r/ynab", "title": "Venmo/Splitwise transactions driving me crazy", "published_date": "2021-07-08", "source_type": "forum_thread", "notes": "Roommate bills, YNAB reconciliation and payments that take up to a week."},
    {"id": "S103", "url": "https://www.reddit.com/r/roommates/comments/1lni3v1/splitwise_is_driving_me_insane_-_anyone_else/", "platform": "Reddit · r/roommates", "title": "Splitwise is driving me insane - anyone else?", "published_date": "2025-06-29", "source_type": "forum_thread", "notes": "Roommate expense entry errors, reminders and a two-week electricity-bill repayment."},
    {"id": "S104", "url": "https://www.reddit.com/r/Frugal/comments/q65xv8/for_those_of_you_with_roommates_how_do_you_manage/", "platform": "Reddit · r/Frugal", "title": "For those of you with roommates, how do you manage shared expenses?", "published_date": "2021-10-11", "source_type": "forum_thread", "notes": "Trip and roommate batching example."},
    {"id": "S105", "url": "https://www.reddit.com/r/budget/comments/1pb9246/how_do_you_track_shared_bills_as_a_couple_so_no/", "platform": "Reddit · r/budget", "title": "How do you track shared bills as a couple so no one forgets? Apps/tools?", "published_date": "2025-12-01", "source_type": "forum_thread", "notes": "Couple using manual entry and month-end settlement."},
    {"id": "S106", "url": "https://www.reddit.com/r/CanadaPersonalFinance/comments/1ugbwmu/not_married_couple_finance_splitting/", "platform": "Reddit · r/CanadaPersonalFinance", "title": "Not married couple finance splitting", "published_date": "2026-06-26", "source_type": "forum_thread", "notes": "Couple using an Excel sheet and one month-end e-transfer."},
    {"id": "S107", "url": "https://www.reddit.com/r/copilotmoney/comments/1i262h8/budgeting_with_splitwise/", "platform": "Reddit · r/copilotmoney", "title": "Budgeting with Splitwise", "published_date": "2025-01-15", "source_type": "forum_thread", "notes": "Couple settling every couple of months; budgeting friction."},
    {"id": "S108", "url": "https://www.reddit.com/r/Chennai/comments/w2nlqy/how_to_ask_your_friends_to_pay_back/", "platform": "Reddit · r/Chennai", "title": "How to ask your friends to pay back?", "published_date": "2022-07-19", "source_type": "forum_thread", "notes": "India-based advice and spreadsheet/Splitwise workarounds."},
    {"id": "S109", "url": "https://www.reddit.com/r/UKPersonalFinance/comments/1w45ikl/what_is_the_best_way_to_open_a_shared_bank/", "platform": "Reddit · r/UKPersonalFinance", "title": "What is the best way to open a shared bank account with partner?", "published_date": "", "source_type": "forum_thread", "notes": "Advice comment only; publication date not captured."},
    {"id": "S110", "url": "https://www.reddit.com/r/roommates/comments/1uaoqdp/how_do_you_keep_track_of_shared_expenses_with/", "platform": "Reddit · r/roommates", "title": "How do you keep track of shared expenses with roommates?", "published_date": "2026-06-20", "source_type": "forum_thread", "notes": "Monthly totalling; includes a commenter who discloses building a receipt app."},
    {"id": "S201", "url": "https://apps.apple.com/us/app/splitwise/id458023433", "retrieval_url": "https://itunes.apple.com/us/rss/customerreviews/page=1/id=458023433/sortby=mostrecent/json", "platform": "Apple App Store · Splitwise (US)", "title": "Splitwise — public App Store reviews (United States)", "published_date": "", "source_type": "app_store_review", "notes": "Each evidence item is one public review identified by Apple's review id; reviewer handles are hashed and never stored."},
    {"id": "S202", "url": "https://apps.apple.com/in/app/splitwise/id458023433", "retrieval_url": "https://itunes.apple.com/in/rss/customerreviews/page=1/id=458023433/sortby=mostrecent/json", "platform": "Apple App Store · Splitwise (India)", "title": "Splitwise — public App Store reviews (India)", "published_date": "", "source_type": "app_store_review", "notes": "India storefront reviews; includes UPI/Google Pay/PhonePe/WhatsApp mentions."},
    {"id": "S203", "url": "https://apps.apple.com/gb/app/splitwise/id458023433", "retrieval_url": "https://itunes.apple.com/gb/rss/customerreviews/page=1/id=458023433/sortby=mostrecent/json", "platform": "Apple App Store · Splitwise (UK)", "title": "Splitwise — public App Store reviews (United Kingdom)", "published_date": "", "source_type": "app_store_review", "notes": "Contains a recording-delay statement that must not be classified as settlement timing."},
    {"id": "S204", "url": "https://apps.apple.com/us/app/tricount-split-settle-bills/id349866256", "retrieval_url": "https://itunes.apple.com/us/rss/customerreviews/page=1/id=349866256/sortby=mostrecent/json", "platform": "Apple App Store · Tricount (US)", "title": "Tricount — public App Store reviews (United States)", "published_date": "", "source_type": "app_store_review", "notes": "Competitor reviews; calculation trust, disputes, partial payments and netting."},
    {"id": "S205", "url": "https://apps.apple.com/us/app/settle-up-group-expenses/id737534985", "retrieval_url": "https://itunes.apple.com/us/rss/customerreviews/page=1/id=737534985/sortby=mostrecent/json", "platform": "Apple App Store · Settle Up (US)", "title": "Settle Up — public App Store reviews (United States)", "published_date": "", "source_type": "app_store_review", "notes": "Competitor reviews; spreadsheet workaround and settled-balance confusion."},
    {"id": "S301", "url": "https://blog.splitwise.com/2011/08/18/using-splitwise-for-group-travel", "platform": "Splitwise Blog", "title": "Using Splitwise for group travel", "published_date": "2011-08-18", "source_type": "product_documentation", "notes": "Company blog describing an internal travel workflow. Product documentation, not independent user research."},
    {"id": "S302", "url": "https://kb.splitwise.com/balances-and-expenses/how-can-i-manage-recurring-expenses", "platform": "Splitwise Help Center", "title": "How can I manage recurring expenses?", "published_date": "", "source_type": "product_documentation", "notes": "Product documentation; posting time of recurring expenses is not a user settlement duration."},
    {"id": "S401", "url": "https://prototypr.io/news/splitwise-a-ux-case-study", "platform": "Prototypr", "title": "Splitwise: A UX case study", "published_date": "2017-10-11", "source_type": "secondary_research", "notes": "Secondary UX case study. Findings are not representative of the market and are kept separate from first-hand evidence."},
]
SOURCE_BY_ID = {s["id"]: s for s in SOURCES}


# ---------------------------------------------------------------------------
# Hacker News evidence specs
# ---------------------------------------------------------------------------

HN_SPECS = [
    # S001 — Ask HN: How do you get people to pay you back?
    {"source_id": "S001", "external_id": "9785083", "author": "ljoshua", "independent": True, "discussion": "hn-9785083"},
    {"source_id": "S001", "external_id": "9786528", "author": "ljoshua", "independent": False, "discussion": "hn-9785083", "note": "Same author and same pizza incident as 9785083; duplicate independent experience."},
    {"source_id": "S001", "external_id": "9785928", "author": "phn", "independent": True, "discussion": "hn-9785083"},
    {"source_id": "S001", "external_id": "9785952", "author": "robotcookies", "independent": True, "discussion": "hn-9785083"},
    {"source_id": "S001", "external_id": "9786230", "author": "nfriedly", "independent": True, "discussion": "hn-9785083"},
    {"source_id": "S001", "external_id": "9786235", "author": "silveira", "independent": True, "discussion": "hn-9785083"},
    {"source_id": "S001", "external_id": "9786129", "author": "redthrowaway", "independent": True, "discussion": "hn-9785083", "note": "Timing phrase 'next week' refers to a second shaming email, not settlement."},
    {"source_id": "S001", "external_id": "9786204", "author": "codingdave", "independent": True, "discussion": "hn-9785083"},
    {"source_id": "S001", "external_id": "9785894", "author": "greggman", "independent": True, "discussion": "hn-9785083"},
    {"source_id": "S001", "external_id": "9786336", "author": "baby", "independent": True, "discussion": "hn-9785083"},
    {"source_id": "S001", "external_id": "9785824", "author": "bliti", "independent": True, "discussion": "hn-9785083"},
    {"source_id": "S001", "external_id": "9785813", "author": "mminer", "independent": True, "discussion": "hn-9785083"},
    # S002 — Show HN: IOU
    {"source_id": "S002", "external_id": "20758388", "author": "joshstrange", "independent": True, "discussion": "hn-20755844"},
    {"source_id": "S002", "external_id": "20758282", "author": "cuddlecake", "independent": True, "discussion": "hn-20755844"},
    {"source_id": "S002", "external_id": "20772823", "author": "modo_", "independent": True, "discussion": "hn-20755844"},
    # S003 — Show HN: Ledger
    {"source_id": "S003", "external_id": "14427901", "author": "manggit", "independent": True, "discussion": "hn-14425403", "trim_after": "Would love for you to play with the app and please reach out with any feedback!", "note": "Founder describes personal motivation and product behaviour; promotional context."},
    # S004 — family debts spreadsheet
    {"source_id": "S004", "external_id": "46270986", "author": "xur17", "independent": True, "discussion": "hn-46264491", "trim_after": "feel like it could be extended to other groups that you implicitly trust."},
    # S005 — GroupMe split the bill
    {"source_id": "S005", "external_id": "5350131", "author": "T-R", "independent": True, "discussion": "hn-5339688"},
    {"source_id": "S005", "external_id": "5345245", "author": "Domenic_S", "independent": True, "discussion": "hn-5339688", "start_at": "Back in the dark ages my roommates and I", "trim_after": "These days you don't even have to go to the bank to deposit them.", "note": "Quoted replies to other commenters (before and after this commenter's own words) were removed."},
    # S006 — Divide Your Rent Fairly
    {"source_id": "S006", "external_id": "7666703", "author": "joshstrange", "independent": True, "discussion": "hn-7666501"},
    {"source_id": "S006", "external_id": "7666898", "author": "mseebach", "independent": True, "discussion": "hn-7666501"},
    {"source_id": "S006", "external_id": "7667844", "author": "urthos", "independent": True, "discussion": "hn-7666501", "trim_after": "To each his or her own!", "status": "product_documentation"},
    # S007 — Thanks to Venmo
    {"source_id": "S007", "external_id": "14835566", "author": "aviraldg", "independent": True, "discussion": "hn-14833269"},
    {"source_id": "S007", "external_id": "14834033", "author": "uiri", "independent": True, "discussion": "hn-14833269"},
    {"source_id": "S007", "external_id": "21518177", "author": "basch", "independent": True, "discussion": "hn-21516904"},
    # S008 — parties
    {"source_id": "S008", "external_id": "22130181", "author": "bluesroo", "independent": True, "discussion": "hn-22127845"},
    # S009 — debt collecting email
    {"source_id": "S009", "external_id": "462345", "author": "inovica", "independent": True, "discussion": "hn-462259", "trim_after": "they forget them.", "note": "Only the first three sentences are used; the rest concerns professional billing."},
    # S010 — a month's rent is an amount, not a duration
    {"source_id": "S010", "external_id": "830923", "author": "yalurker", "independent": True, "discussion": "hn-829502"},
]


# ---------------------------------------------------------------------------
# Apple App Store review specs
# ---------------------------------------------------------------------------

APPLE_FEEDS = {
    "S201": {"country": "us", "app_id": "458023433", "name": "Splitwise"},
    "S202": {"country": "in", "app_id": "458023433", "name": "Splitwise"},
    "S203": {"country": "gb", "app_id": "458023433", "name": "Splitwise"},
    "S204": {"country": "us", "app_id": "349866256", "name": "Tricount"},
    "S205": {"country": "us", "app_id": "737534985", "name": "Settle Up"},
}

APPLE_SPECS = [
    {"source_id": "S201", "review_id": "14925792316"},
    {"source_id": "S201", "review_id": "14914408411"},
    {"source_id": "S201", "review_id": "14924855005"},
    {"source_id": "S201", "review_id": "14886643797"},
    {"source_id": "S201", "review_id": "14781314139"},
    {"source_id": "S201", "review_id": "14841642959"},
    {"source_id": "S201", "review_id": "14739881141"},
    {"source_id": "S201", "review_id": "14699831989"},
    {"source_id": "S202", "review_id": "13992217319"},
    {"source_id": "S202", "review_id": "14075491325"},
    {"source_id": "S202", "review_id": "13349242539"},
    {"source_id": "S203", "review_id": "14649487829", "note": "Weeks refer to adding all expense items, not to settlement."},
    {"source_id": "S204", "review_id": "14678432749", "start": "Settlement apps just have a hard time", "end": "it becomes disputed."},
    {"source_id": "S204", "review_id": "13346784971"},
    {"source_id": "S204", "review_id": "14204221523"},
    {"source_id": "S204", "review_id": "14802958442"},
    {"source_id": "S204", "review_id": "12232689965"},
    {"source_id": "S205", "review_id": "11857631188"},
    {"source_id": "S205", "review_id": "11373512253"},
]


# ---------------------------------------------------------------------------
# Reddit / documentation / secondary research specs
# (excerpts are verbatim spans captured from public pages / public search results)
# ---------------------------------------------------------------------------

CURATED = [
    # S101
    {
        "source_id": "S101", "url": SOURCE_BY_ID["S101"]["url"], "discussion": "reddit-1g8msmf", "author": "", "independent": True, "external_id": "post",
        "excerpt": "I have a huge friend circle. For any payment splitting, tracking and settlement, we use Spltwise.\n\nI am a kind of person who generally gets forward to pay for the group (or atleast I used to do earlier). Most of my friends pay back in few weeks, few in months.\n\nBut then there are a few who havent paid me back in a while (>1 year). These expenses are from common expenses we incur whenever we went partying, attended a marriage, etc.\n\nI have tried sending nudges through Spltiwise app and email reminders but no luck. I dont want to look cheap by asking few of friends who owe me couple of thousand bucks at the same time, i want them to clear this up.\n\nI hate the fact that there are people who always gets behind while paying for a group. Worst are those, who doesnt even care for paying back.",
    },
    {
        "source_id": "S101", "url": "https://www.reddit.com/r/AskIndia/comments/1g8msmf/comment/lt0khgh/", "discussion": "reddit-1g8msmf", "author": "comment-lt0khgh", "independent": True, "external_id": "lt0khgh",
        "excerpt": "Next time, make sure you settle up within a week. Anything more, and they forget all the fun they had and only remember you asking them money.",
    },
    {
        "source_id": "S101", "url": "https://www.reddit.com/r/AskIndia/comments/1g8msmf/comment/lt0vzmb/", "discussion": "reddit-1g8msmf", "author": "comment-lt0vzmb", "independent": True, "external_id": "lt0vzmb",
        "excerpt": "If you guys have a common WhatsApp group, just put the message there that guys please clear up the splitwise debts, need the money! I usually do that. If they clear well and good, if not put a gentle reminder in the group again pointing out the names.",
    },
    # S102
    {
        "source_id": "S102", "url": SOURCE_BY_ID["S102"]["url"], "discussion": "reddit-oga0dp", "author": "", "independent": True, "external_id": "post",
        "excerpt": "But these transactions have been absolutely driving me crazy because Splitwise simplifies debts, which makes it hard to track which Venmo transactions match up with which budget category. Additionally, because my roommates sometimes take up to a week to pay me back, it's impossible to keep track of who still owes me within YNAB without leaving categories red, which I obviously don't want to do.",
    },
    # S103
    {
        "source_id": "S103", "url": SOURCE_BY_ID["S103"]["url"], "discussion": "reddit-1lni3v1", "author": "", "independent": True, "external_id": "post",
        "excerpt": "We use Splitwise, and it helps... kind of.\n\nEvery time someone pays for something, they’re supposed to add it to the app. Except half the time they forget, or don’t do it until days later, or input it wrong.\n\nI had to remind my roommates three times to input their expenses so that we could settle up. It took two weeks for me to get paid back for our giant $350 electricity bill. Luckily we didn’t run into the daily limits or it would have taken longer.\n\nIt’s basically a part-time job just keeping track of who owes what.\n\nI guess we could just Venmo every time someone pays something, but that's just as much work.",
    },
    # S104
    {
        "source_id": "S104", "url": "https://www.reddit.com/r/Frugal/comments/q65xv8/comment/hgabg12/", "discussion": "reddit-q65xv8", "author": "comment-hgabg12", "independent": True, "external_id": "hgabg12",
        "excerpt": "Agree with split wise. I’ve used it for trips woth people and the nice feature is it does all the math for you so instead of transferring money any time you buy something, you can “close it out” after a month or something and it will tell you the net cost of how much you owe. So like, if you spent $50 on group toilet paper and your roommate spent $40 on group groceries that month, the app will say your roommate owes you $5. That’s it!",
    },
    # S105
    {
        "source_id": "S105", "url": SOURCE_BY_ID["S105"]["url"], "discussion": "reddit-1pb9246", "author": "", "independent": True, "external_id": "post",
        "excerpt": "I love splitwise for this, it has everything you need. But it’s not automatic, if it’s not a scheduled transaction then you have to input it. Also, if you can make it work, you can just have about half the bills paid for by each party every month and splitwise will let you know who needs to send how much to the other person at the end of the month (or really at any time, but it sends an email on the last day of the month.)",
    },
    # S106
    {
        "source_id": "S106", "url": "https://www.reddit.com/r/CanadaPersonalFinance/comments/1ugbwmu/comment/otzl6ol/", "discussion": "reddit-1ugbwmu", "author": "comment-otzl6ol", "independent": True, "external_id": "otzl6ol",
        "excerpt": "I make slightly more than my partner so we split 53/47. We just have an excel sheet and put in all the shared expenses and who paid it and at the end of the month whoever owes more sends an e transfer and then we clear it. No need for extra account or trying to decipher all the other persons spending.",
    },
    # S107
    {
        "source_id": "S107", "url": SOURCE_BY_ID["S107"]["url"], "discussion": "reddit-1i262h8", "author": "", "independent": True, "external_id": "post",
        "excerpt": "My wife and I use Splitwise to share transactions. Is there anyway to account for that with Copilot? We usually only settle up every couple of months. Trying to setup a better budget but I feel like sharing expenses that way is making the budgeting difficult.",
    },
    # S108
    {
        "source_id": "S108", "url": SOURCE_BY_ID["S108"]["url"], "discussion": "reddit-w2nlqy", "author": "comment-spreadsheet", "independent": True, "external_id": "comment-spreadsheet",
        "excerpt": "I usually end up paying and make a google sheet and send it to everyone with how much they have to pay. Add paid to the next column if they paid. We also use Splitwise but in your case I don’t think people will sit and install the app. Either way, it’s your money, you shouldn’t hesitate to ask.",
    },
    {
        "source_id": "S108", "url": "https://www.reddit.com/r/Chennai/comments/w2nlqy/comment/igr8brc/", "discussion": "reddit-w2nlqy", "author": "comment-igr8brc", "independent": True, "external_id": "igr8brc",
        "excerpt": "Use Splitwise app.. invite your friends to the app and make them know how much they owe..\n\nMake it a habit to log your spendings as a group.. and settle the balances periodically.. the app has been really helpful.. now all my friends just update their spendings whenever it’s a dutch..\n\nBottom line is make it a habit among your group .. it’s healthy",
    },
    {
        "source_id": "S108", "url": "https://www.reddit.com/r/Chennai/comments/w2nlqy/comment/igrvaid/", "discussion": "reddit-w2nlqy", "author": "comment-igrvaid", "independent": True, "external_id": "igrvaid",
        "excerpt": "I get a sense from your message that you guys don’t hang out too often and they aren’t quite your “friends” yet. Speak to that one friend you are close to, in this group and ask him what you can do about it (this way u make him party to your idea). This also ensures you don’t come across as a cheapskate. Propose the splitwise app thing only if you guys plan to hang out regularly in the future.",
    },
    # S109
    {
        "source_id": "S109", "url": SOURCE_BY_ID["S109"]["url"], "discussion": "reddit-1w45ikl", "author": "comment-advice", "independent": True, "external_id": "comment-advice",
        "excerpt": "SplitWise to keep a running tally of bills/groceries/outgoings etc throughout the month and settle it at the end of the month. easiest way maybe to open a new",
    },
    # S110
    {
        "source_id": "S110", "url": "https://www.reddit.com/r/roommates/comments/1uaoqdp/comment/osr12j7/", "discussion": "reddit-1uaoqdp", "author": "comment-osr12j7", "independent": True, "external_id": "osr12j7",
        "excerpt": "We used Splitwise, and would total it up every month. We used it on trips with multiple people. If there’s a difference at the end of the month, the other person pays.",
    },
    {
        "source_id": "S110", "url": "https://www.reddit.com/r/roommates/comments/1uaoqdp/comment/ot1yu0i/", "discussion": "reddit-1uaoqdp", "author": "comment-ot1yu0i", "independent": True, "external_id": "ot1yu0i",
        "excerpt": "two things actually helped: a fixed settle day, like the monthly totalling someone mentioned above, and a photo of the receipt so there's no second argument about whether it was 40 or 60. i ended up building an app around that second part, Receiptify: Bill Split Scan (full disclosure, i made it), where your roommate taps their own items off the scan instead of you writing it all out. but honestly the monthly settle day is 80% of it and that part's free, if pipsplit is already working for you there's no reason to switch",
        "note": "Commenter discloses building a receipt-scanning app; treat as opinion with a conflict of interest.",
    },
    # S301 documentation
    {
        "source_id": "S301", "url": SOURCE_BY_ID["S301"]["url"], "discussion": "doc-splitwise-group-travel", "author": "splitwise-blog", "independent": True, "external_id": "group-travel",
        "excerpt": "Once one of us enters the expense on the site (say, a grocery run), we just forget about it until the end of the trip. Kara loves how the site reduces the number of payments, so that if Rebecca owes Kara money and Kara owes Eve money, it just keeps track of the balances so that in the end Rebecca owes Eve. At the end, you can also see how much the whole trip cost you individually, which is a bitch to figure out without a computer.",
    },
    # S302 documentation
    {
        "source_id": "S302", "url": SOURCE_BY_ID["S302"]["url"], "discussion": "doc-splitwise-recurring", "author": "splitwise-kb", "independent": True, "external_id": "recurring-expenses",
        "excerpt": "Recurring expenses post within the same hour they were originally added. Unless you stop them or remove an involved group member from the group, recurring expenses will repeat forever.\nWhen adding a recurring expense, you can also choose to set an email reminder before each recurrence is posted. The reminder will be sent to all members on the expense.",
    },
    # S401 secondary research
    {
        "source_id": "S401", "url": SOURCE_BY_ID["S401"]["url"], "discussion": "research-prototypr-1", "author": "prototypr-ux-study", "independent": True, "external_id": "study-payments-1",
        "excerpt": "Payment through the app is still not commonly used because users always make cash payments and then forget to ‘Settle up’ in the app.",
        "note": "Secondary UX case study claim, not a first-hand account.",
    },
    {
        "source_id": "S401", "url": SOURCE_BY_ID["S401"]["url"], "discussion": "research-prototypr-2", "author": "prototypr-ux-study", "independent": True, "external_id": "study-reminders-2",
        "excerpt": "The reminder is sent as an e-mail to the registered e-mail ID. During the user study, it was pointed out that not everybody checks their email. Sometimes, the registered ID is an old e-mail account, created long long ago for social media notifications. So there is a high chance that the Reminder e-mails go unread.",
        "note": "Secondary UX case study claim, not a first-hand account.",
    },
]


# ---------------------------------------------------------------------------
# Build
# ---------------------------------------------------------------------------

def build_hn():
    cache: dict[str, dict] = {}
    evidence = []
    for spec in HN_SPECS:
        eid = spec["external_id"]
        if eid not in cache:
            cache[eid] = fetch_json(f"https://hn.algolia.com/api/v1/items/{eid}")
        item = cache[eid]
        text = strip_html(item.get("text") or "")
        if spec.get("start_at"):
            marker = spec["start_at"]
            idx = text.find(marker)
            if idx < 0:
                raise RuntimeError(f"start marker not found for HN {eid}: {marker[:60]}")
            text = text[idx:]
        if spec.get("trim_after"):
            marker = spec["trim_after"]
            idx = text.find(marker)
            if idx < 0:
                # Try a normalised search to find the span in the original text.
                nt = norm_text(text)
                nm = norm_text(marker)
                mi = nt.find(nm)
                if mi < 0:
                    raise RuntimeError(f"trim marker not found for HN {eid}: {marker[:60]}")
                # Fallback: split the marker into sentences and stop at the first missing.
                raise RuntimeError(f"trim marker mismatch for HN {eid}: {marker[:60]}")
            text = text[: idx + len(marker)]
        if not text:
            raise RuntimeError(f"Empty HN item {eid}")
        src = SOURCE_BY_ID[spec["source_id"]]
        author = spec.get("author", "")
        evidence.append({
            "source_id": spec["source_id"],
            "url": f"https://news.ycombinator.com/item?id={eid}",
            "external_id": eid,
            "discussion_id": spec["discussion"],
            "author_key": author_key("hackernews", author),
            "independent_experience": bool(spec["independent"]),
            "excerpt": text,
            "source_type": src["source_type"],
            "evidence_type_hint": "product_documentation" if spec.get("status") == "product_documentation" else None,
            "notes": spec.get("note", ""),
        })
    return evidence


def build_apple():
    feeds: dict[str, list[dict]] = {}
    evidence = []
    for spec in APPLE_SPECS:
        sid = spec["source_id"]
        feed = APPLE_FEEDS[sid]
        if sid not in feeds:
            entries = []
            for page in range(1, 7):
                url = f"https://itunes.apple.com/{feed['country']}/rss/customerreviews/page={page}/id={feed['app_id']}/sortby=mostrecent/json"
                try:
                    data = fetch_json(url)
                except Exception:
                    continue
                batch = [e for e in (data.get("feed", {}).get("entry") or []) if e.get("im:rating")]
                entries.extend(batch)
                if len(batch) < 40:
                    break
            feeds[sid] = entries
        match = next((e for e in feeds[sid] if str(e.get("id", {}).get("label", "")) == spec["review_id"]), None)
        if not match:
            raise RuntimeError(f"Review {spec['review_id']} not found in feed {sid}")
        content = clean_text(match.get("content", {}).get("label", ""))
        title = clean_text(match.get("title", {}).get("label", ""))
        if spec.get("start"):
            si = content.find(spec["start"])
            if si < 0:
                raise RuntimeError(f"start marker not found in review {spec['review_id']}")
            content = content[si:]
        if spec.get("end"):
            ei = content.find(spec["end"])
            if ei < 0:
                raise RuntimeError(f"end marker not found in review {spec['review_id']}")
            content = content[: ei + len(spec["end"])]
        if not content:
            raise RuntimeError(f"Empty review {spec['review_id']}")
        author = match.get("author", {}).get("name", {}).get("label", spec["review_id"])
        list_url = f"https://apps.apple.com/{feed['country']}/app/"
        src = SOURCE_BY_ID[sid]
        evidence.append({
            "source_id": sid,
            "url": src["url"],
            "external_id": spec["review_id"],
            "discussion_id": f"as-{feed['country']}-{spec['review_id']}",
            "author_key": author_key(f"appstore-{feed['country']}", author),
            "independent_experience": True,
            "excerpt": content,
            "source_type": "app_store_review",
            "evidence_type_hint": None,
            "review_title": title,
            "review_rating": int(match.get("im:rating", {}).get("label", 0) or 0),
            "review_date": (match.get("updated", {}).get("label", "") or "")[:10],
            "notes": spec.get("note", ""),
        })
    return evidence


def build():
    hn = build_hn()
    apple = build_apple()
    curated = []
    for item in CURATED:
        src = SOURCE_BY_ID[item["source_id"]]
        curated.append({
            **item,
            "source_type": src["source_type"],
            "evidence_type_hint": None,
            "author_key": author_key(src["platform"], item.get("author", "") or f"anon-{item['external_id']}") if item.get("author") else "",
        })
    corpus = {
        "metadata": {
            "title": "Seed public-feedback corpus",
            "built_at": today(),
            "description": "Convenience sample of public comments, reviews and documents about shared-expense coordination and settlement. Not representative of any market.",
            "method": "Hacker News via public Algolia API; App Store via public Apple RSS feeds; Reddit, documentation and secondary research from public pages/search results. Curated and assembled for this engine demo.",
            "cautions": [
                "Public online feedback is self-selected and not market-representative.",
                "Reddit excerpts were captured from public search results; full threads were not logged in.",
                "App-store feeds show recent reviews, not a random or historical sample.",
                "Human-review labels in the benchmark are author-assigned and should be replaced by independent annotators before production use.",
            ],
        },
        "sources": SOURCES,
        "evidence": hn + apple + curated,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(corpus, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote {OUT} with {len(SOURCES)} sources and {len(corpus['evidence'])} evidence items ({len(hn)} HN, {len(apple)} App Store, {len(curated)} curated).")


if __name__ == "__main__":
    build()

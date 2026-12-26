"""Sample notes for the ClearBy demo (served in /api/meta)."""

from __future__ import annotations

SAMPLES = [
    {
        "id": "trip",
        "title": "Trip · Goa weekend",
        "blurb": "Five friends, shorthand amounts, an unequal dessert split, a personal item, a part-payment and one line with no participants.",
        "norm": "this_week",
        "note": (
            "Goa trip 20-22 Dec\n"
            "A paid 2k for cab from airport, all 5\n"
            "B paid 1,250 for villa booking (4 of us: A, B, C, D)\n"
            "C paid 840 for lunch — all except D (D was at the beach)\n"
            "A paid 450 for snacks\n"
            "B paid 599 for fuel, only B and D\n"
            "D paid 180 for his own smoothie (personal, not shared)\n"
            "C paid 300 for dessert — split 2:1 between C and B\n"
            "B gave A 1,000 via gpay\n"
            "E paid 250 for parking, all 5"
        ),
    },
    {
        "id": "flatmates",
        "title": "Flatmates · December",
        "blurb": "Four flatmates, month-end clearing, a bill with no participant list, and a part-payment towards electricity.",
        "norm": "month_end",
        "note": (
            "Dec flat stuff\n"
            "A paid 16,000 for rent, all 4\n"
            "B paid 2,400 for the electricity bill — all 4\n"
            "C paid 1,280 for groceries (A, B, C, D)\n"
            "A paid 600 for maid, all 4\n"
            "C paid 399 for gas cylinder, all 4\n"
            "D paid 150 for his own medicines (personal, not shared)\n"
            "A paid 620 for internet, all 4\n"
            "D gave B 700 towards electricity\n"
            "C paid 540 for the plumber"
        ),
    },
    {
        "id": "friends",
        "title": "Friends · Friday night",
        "blurb": "Three friends, a Hinglish line (\"sabne\" = everyone), part-payments and same-day clearing.",
        "norm": "same_day",
        "note": (
            "Friday night plan\n"
            "A paid 900 for dinner (A, B, C)\n"
            "B paid 240 for auto, sabne\n"
            "C paid 150 for chai, only C and A\n"
            "B paid 400 for movie tickets, all 3\n"
            "A gave C 200"
        ),
    },
    {
        "id": "manali",
        "title": "Trip · Manali (nearly settled)",
        "blurb": "Four friends, two part-payments, one person left out of the bonfire, a personal item, and a 7-day checkpoint.",
        "norm": "within_7",
        "note": (
            "Manali trip:\n"
            "A paid 4,800 for hotel, all 4\n"
            "B paid 1,100 for dinner (A, B, D)\n"
            "B gave A 1,200\n"
            "C gave A 800\n"
            "D paid 350 for bonfire, all except B\n"
            "C paid 220 for his own medicines (personal, not shared)"
        ),
    },
]

SAMPLE_BY_ID = {sample["id"]: sample for sample in SAMPLES}

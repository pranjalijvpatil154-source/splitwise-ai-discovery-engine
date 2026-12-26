"""Deterministic analyzer tests: timing boundaries, decoys, evidence types, themes, methods."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _helpers import ROOT  # noqa: E402,F401

from engine.analyzer import analyze_text  # noqa: E402
from engine.config import EVIDENCE_TYPES, SEGMENTS, THEMES, TIMING_CATEGORIES  # noqa: E402
from engine.utils import norm_text  # noqa: E402


TIMING_CASES = [
    # fast: 0-1 day
    ("I paid him back the same day.", "fast"),
    ("I'll pay you back the next day.", "fast"),
    # within_7: 2-7 days inclusive
    ("My roommates sometimes take up to a week to pay me back.", "within_7"),
    ("She Venmo'd me three days later.", "within_7"),
    ("My roommate paid me back within 2 days.", "within_7"),
    ("He paid me back a couple of days later.", "within_7"),
    ("It’s been almost 5 days still money not deposited", "within_7"),
    ("I sent a reminder the next week and he paid me two days later.", "within_7"),
    # after_7: 8+ days
    ("It took two weeks for me to get paid back for our giant $350 electricity bill.", "after_7"),
    ("It took about ten days for everyone to pay.", "after_7"),
    ("It basically takes over a week for anyone to get their money.", "after_7"),
    ("It took a couple of months for the landlord to return the deposit.", "after_7"),
    # periodic: intentional recurring cadence
    ("We settle up every month.", "periodic"),
    ("We usually only settle up every couple of months.", "periodic"),
    ("We settle it at the end of the month.", "periodic"),
    ("We settle up when someone remembers, maybe every few weeks.", "periodic"),
    # unclear: no duration, a replacement amount, a decoy duration, or a range crossing 7 days
    ("We just settled at the end of the trip.", "unclear"),
    ("Then send another one the next week with the one or two stragglers listed.", "unclear"),
    ("imagine you go on a trip and 1 person pays to keep things simple- but now it would take weeks just to get all items added on Splitwise.", "unclear"),
    ("I've had a friend/roommate owe me a month's rent without any problem.", "unclear"),
    ("It can take up to weeks to withdraw the funds.", "unclear"),
    ("He still hasn't paid me back.", "unclear"),
    ("I eat in large groups often and we only split evenly on occasion.", "unclear"),
    ("I usually pay my friend back within a week or two.", "unclear"),
    ("I'll pay you back on Friday.", "unclear"),
]


class TimingTests(unittest.TestCase):
    def test_timing_cases(self):
        for text, expected in TIMING_CASES:
            with self.subTest(text=text):
                result = analyze_text(text)
                self.assertEqual(result["timing_category"], expected)
                self.assertIn(result["timing_category"], TIMING_CATEGORIES)

    def test_explicit_spans_are_parsed_to_days(self):
        cases = [
            ("I paid him back the same day.", 0.0, 0.0, "same day"),
            ("She Venmo'd me three days later.", 3.0, 3.0, "three days later"),
            ("My roommates sometimes take up to a week to pay me back.", 0.0, 7.0, "up to a week"),
            ("It took about ten days for everyone to pay.", 10.0, 10.0, "took about ten days"),
            ("It took two weeks for me to get paid back.", 14.0, 14.0, "took two weeks"),
        ]
        for text, lo, hi, phrase in cases:
            with self.subTest(text=text):
                result = analyze_text(text)
                self.assertEqual(result["timing_days_min"], lo)
                self.assertEqual(result["timing_days_max"], hi)
                self.assertEqual(result["timing_evidence"], phrase)

    def test_stated_span_is_a_verbatim_substring(self):
        for text, _ in TIMING_CASES:
            result = analyze_text(text)
            if result["timing_evidence"]:
                with self.subTest(text=text):
                    self.assertIn(norm_text(result["timing_evidence"]), norm_text(text))

    def test_unsettled_without_duration_is_flagged_but_stays_unclear(self):
        result = analyze_text("He still hasn't paid me back.")
        self.assertEqual(result["timing_category"], "unclear")
        self.assertTrue(result["unsettled"])
        self.assertEqual(result["timing_evidence"], "")

    def test_reminder_is_not_treated_as_settlement_timing(self):
        # The reminder was sent "the next week", but the money arrived two days later.
        result = analyze_text("I sent a reminder the next week and he paid me two days later.")
        self.assertEqual(result["timing_category"], "within_7")
        self.assertEqual(result["timing_evidence"], "two days later")


class EvidenceTypeTests(unittest.TestCase):
    def test_first_hand_advice_research_and_documentation_boundaries(self):
        cases = [
            ("I paid him back the same day.", None, "first_hand_experience"),
            ("You should ask your friends to pay you back the same day.", None, "advice"),
            ("The study found that 40% of roommates settle monthly.", None, "secondary_research"),
            ("Splitwise lets you add expenses and settle up.", {"source_type": "product_documentation"}, "product_documentation"),
            ("He hasn't paid me back because he forgot his wallet.", None, "commenter_experience"),
            ("I hate asking my friends for money after I pay for dinner.", None, "first_hand_experience"),
        ]
        for text, context, expected in cases:
            with self.subTest(text=text):
                result = analyze_text(text, context)
                self.assertEqual(result["evidence_type"], expected)
                self.assertIn(result["evidence_type"], EVIDENCE_TYPES)

    def test_low_signal_text_stays_unknown(self):
        result = analyze_text("Splitwise is a great app for tracking shared expenses.")
        self.assertEqual(result["timing_category"], "unclear")
        self.assertEqual(result["evidence_type"], "unknown")
        self.assertEqual(result["themes"], [])


class ThemeAndReasonTests(unittest.TestCase):
    def test_theme_cues_and_verbatim_evidence(self):
        cases = [
            ("I hate asking my friends for money after I pay for dinner.", ["social_discomfort"]),
            ("I always forget who paid for what.", ["forgetfulness", "incorrect_expense_records"]),
            ("He never pays me back on time; I have to chase him.", ["trust_and_accountability"]),
            ("I can't afford to pay him back until payday.", ["cash_flow_constraints"]),
        ]
        for text, expected in cases:
            with self.subTest(text=text):
                result = analyze_text(text)
                self.assertEqual(result["themes"], expected)
                for theme in expected:
                    self.assertIn(theme, THEMES)
                    quotes = result["theme_evidence"].get(theme, [])
                    self.assertTrue(quotes, f"expected at least one quote for {theme}")
                    for quote in quotes:
                        self.assertIn(quote.lower(), text.lower())

    def test_explicit_reason_is_a_verbatim_causal_clause(self):
        text = "He hasn't paid me back because he forgot his wallet."
        result = analyze_text(text)
        self.assertEqual(result["explicit_reason"], "because he forgot his wallet.")
        self.assertIn(result["explicit_reason"].lower(), text.lower())

    def test_product_origin_story_is_not_treated_as_a_settlement_reason(self):
        result = analyze_text("I built an app because my roommates kept forgetting to pay me.")
        self.assertEqual(result["explicit_reason"], "Not stated")

    def test_workaround_is_verbatim(self):
        text = "I use Splitwise instead of Venmo because it keeps a running balance."
        result = analyze_text(text)
        self.assertEqual(result["workaround"], text)
        self.assertEqual(result["explicit_reason"], "because it keeps a running balance.")
        self.assertIn("convenience_and_fewer_transfers", result["themes"])


class RoleSegmentMethodTests(unittest.TestCase):
    def test_role_and_segment_cues(self):
        payer = analyze_text("I paid him back the same day.")
        self.assertEqual(payer["role"], "payer")

        roommates = analyze_text("I use Venmo and Splitwise for our shared rent.")
        self.assertEqual(roommates["segment"], "roommates")

        travel = analyze_text("We have a rule that whoever books the trip pays first.")
        self.assertEqual(travel["segment"], "travel_groups")
        for key in (roommates["segment"], travel["segment"]):
            self.assertIn(key, SEGMENTS)

    def test_methods_cover_apps_rails_and_manual_tools(self):
        card_upi = analyze_text("I paid with my credit card and they sent me a UPI transfer.")
        self.assertEqual([m["key"] for m in card_upi["methods"]], ["card", "upi"])
        self.assertEqual({m["group"] for m in card_upi["methods"]}, {"rail"})
        for method in card_upi["methods"]:
            self.assertTrue({"key", "label", "group"}.issubset(method))

        spreadsheet = analyze_text("I keep a spreadsheet for shared bills.")
        self.assertEqual([m["key"] for m in spreadsheet["methods"]], ["spreadsheet"])
        self.assertEqual(spreadsheet["methods"][0]["group"], "manual")

        apps = analyze_text("I use Venmo and Splitwise for our shared rent.")
        self.assertEqual([m["key"] for m in apps["methods"]], ["venmo", "splitwise"])

        cash = analyze_text("We just use cash.")
        self.assertEqual([m["key"] for m in cash["methods"]], ["cash"])

    def test_analyze_text_returns_expected_contract(self):
        result = analyze_text("My roommate paid me back within 2 days.")
        for key in (
            "timing_category", "timing_label", "timing_evidence", "timing_basis",
            "evidence_type", "themes", "theme_evidence", "role", "segment",
            "explicit_reason", "workaround", "actual_behaviour", "methods",
            "confidence", "ai_summary",
        ):
            self.assertIn(key, result)
        self.assertGreaterEqual(result["confidence"], 0)
        self.assertLessEqual(result["confidence"], 1)


if __name__ == "__main__":
    unittest.main()

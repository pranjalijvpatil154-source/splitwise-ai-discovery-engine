"""Support counting, pattern discovery, corpus overview and opportunity hypotheses."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _helpers import seeded_conn  # noqa: E402

from engine import opportunities, patterns  # noqa: E402
from engine.config import THEMES, TIMING_ORDER  # noqa: E402


def _item(eid, discussion_id="", independent=False, evidence_type="first_hand_experience"):
    return {
        "id": eid,
        "discussion_id": discussion_id,
        "independent_experience": independent,
        "evidence_type": evidence_type,
    }


class SupportCountingTests(unittest.TestCase):
    def test_discussion_counts_once_unless_independent_is_confirmed(self):
        items = [
            # D1: two unconfirmed comments -> one unit (the first by id)
            _item("A01", "D1"),
            _item("A02", "D1"),
            # D2: confirmed independent experiences each count; unconfirmed rows are not extra units
            _item("A03", "D2", independent=True),
            _item("A04", "D2", independent=True),
            _item("A05", "D2"),
            # D3: no confirmed independent row -> one unit
            _item("B01", "D3", evidence_type="opinion"),
            _item("B02", "D3"),
            # No discussion id: each row is its own discussion
            _item("C01", ""),
            _item("C02", ""),
        ]
        reps = patterns.support_units(items)
        self.assertEqual([r["id"] for r in reps], ["A01", "A03", "A04", "B01", "C01", "C02"])

        summary = patterns.support_summary(items)
        self.assertEqual(summary["evidence_items"], 9)
        self.assertEqual(summary["distinct_discussions"], 5)
        self.assertEqual(summary["support_units"], 6)
        self.assertEqual(summary["confirmed_independent_experiences"], 2)
        # first-hand representatives: A01, A03, A04, C01, C02 (B01 is opinion)
        self.assertEqual(summary["first_hand_units"], 5)
        self.assertEqual(summary["unit_evidence_ids"], ["A01", "A03", "A04", "B01", "C01", "C02"])

    def test_duplicate_comments_in_one_thread_never_count_twice_by_default(self):
        items = [_item(f"X{i:02d}", "SAME-THREAD") for i in range(1, 8)]
        self.assertEqual(len(patterns.support_units(items)), 1)
        self.assertEqual(patterns.support_summary(items)["support_units"], 1)


class SeededPatternTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.conn = seeded_conn()
        cls.payload = patterns.build_patterns(cls.conn)

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()

    def test_corpus_overview_matches_seed_and_unit_rules(self):
        corpus = self.payload["corpus"]
        self.assertEqual(corpus["evidence_total"], 66)
        self.assertEqual(corpus["source_total"], 28)
        self.assertEqual(corpus["discussion_total"], 44)
        self.assertEqual(corpus["support_units_total"], 65)
        self.assertEqual(corpus["confirmed_independent_experiences"], 65)
        self.assertLess(corpus["support_units_total"], corpus["evidence_total"])
        self.assertEqual(corpus["human_validated"], 0)
        self.assertEqual(corpus["engine_modes"], {"heuristic": 66})

    def test_timing_distribution_reports_evidence_and_support_units_separately(self):
        dist = self.payload["timing_distribution"]
        self.assertEqual(dist["total_evidence"], 66)
        self.assertEqual(dist["total_support_units"], 65)
        by_ev = {row["key"]: row["count"] for row in dist["by_evidence"]}
        by_units = {row["key"]: row["count"] for row in dist["by_support_units"]}
        self.assertEqual([row["key"] for row in dist["by_evidence"]], TIMING_ORDER)
        self.assertEqual(by_ev, {"fast": 0, "within_7": 3, "after_7": 2, "periodic": 9, "unclear": 52})
        self.assertEqual(by_units, {"fast": 0, "within_7": 3, "after_7": 2, "periodic": 9, "unclear": 51})
        self.assertEqual(sum(by_ev.values()), 66)
        self.assertEqual(sum(by_units.values()), 65)
        self.assertAlmostEqual(dist["timing_clarity"]["evidence_pct"], 21.2, places=1)
        self.assertIn("not market settlement speed", dist["timing_clarity"]["note"].lower())

    def test_theme_patterns_cover_all_nine_themes_and_are_ranked_by_support(self):
        themes = self.payload["theme_patterns"]
        self.assertEqual(len(themes), 9)
        self.assertEqual({t["theme"] for t in themes}, set(THEMES))
        self.assertEqual(themes[0]["theme"], "product_friction")
        self.assertEqual(themes[1]["theme"], "convenience_and_fewer_transfers")
        self.assertEqual([t["rank"] for t in themes], list(range(1, 10)))
        support_counts = [t["support"]["support_units"] for t in themes]
        self.assertEqual(support_counts, sorted(support_counts, reverse=True))
        for theme in themes:
            self.assertEqual(theme["content_type"], "ai_interpretation")
            self.assertLessEqual(theme["support"]["support_units"], theme["support"]["evidence_items"])
            self.assertTrue(theme["caveats"])
            self.assertTrue(theme["evidence_ids"])
            self.assertTrue(theme["sources"])
            for src in theme["sources"]:
                self.assertTrue(src["url"].startswith("http"))

    def test_outcome_patterns_keep_unclear_and_empty_categories_explicit(self):
        outcomes = {o["timing_category"]: o for o in self.payload["outcome_patterns"]}
        self.assertEqual(list(outcomes.keys()), TIMING_ORDER)
        self.assertEqual(outcomes["fast"]["support"]["evidence_items"], 0)
        self.assertIn("evidence gap", outcomes["fast"]["empty_note"].lower())
        self.assertEqual(outcomes["unclear"]["support"]["evidence_items"], 52)
        self.assertEqual(outcomes["unclear"]["support"]["support_units"], 51)
        self.assertEqual(outcomes["within_7"]["support"]["support_units"], 3)
        self.assertEqual(outcomes["after_7"]["support"]["support_units"], 2)
        self.assertEqual(outcomes["periodic"]["support"]["support_units"], 9)

    def test_contradictions_and_nuance_are_explicit(self):
        items = self.payload["contradictions_and_nuance"]
        titles = " | ".join(c["title"] for c in items)
        self.assertGreaterEqual(len(items), 4)
        self.assertIn("Periodic settlement", titles)
        self.assertIn("does not state settlement timing", titles)
        self.assertIn("No direct 0", titles)
        self.assertIn("documentation and secondary research", titles.lower())

    def test_method_landscape_includes_apps_rails_channels_and_manual_methods(self):
        landscape = self.payload["landscape"]
        groups = {g["group"]: g for g in landscape["methods"]}
        self.assertTrue({"app", "rail", "coordination", "manual"}.issubset(groups))
        self.assertGreater(landscape["method_mentions_total"], 0)
        splitwise = next(m for m in groups["app"]["methods"] if m["key"] == "splitwise")
        self.assertGreater(splitwise["count"], 0)
        self.assertIn("Absence of a method is not evidence", landscape["note"])


class OpportunityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.conn = seeded_conn()
        cls.payload = opportunities.build_opportunities(cls.conn)

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()

    def test_all_opportunities_are_hypotheses_within_constraints(self):
        opps = self.payload["opportunities"]
        self.assertEqual(len(opps), 9)
        self.assertEqual([o["rank"] for o in opps], list(range(1, len(opps) + 1)))
        for opp in opps:
            self.assertEqual(opp["content_type"], "unvalidated_hypothesis")
            self.assertTrue(opp["constraint_check"]["within_constraints"])
            self.assertEqual(len(opp["constraint_check"]["prohibited_directions"]), 4)
            self.assertTrue(opp["evidence_ids"])
            self.assertTrue(opp["what_would_need_to_be_true"])
            self.assertTrue(opp["suggested_experiment"])
            self.assertTrue(opp["caveats"])
            self.assertIn("hypothes", (opp["hypothesis"] + " " + self.payload["disclaimer"]).lower())

    def test_weighted_index_is_descending_and_matches_formula(self):
        opps = self.payload["opportunities"]
        indices = [o["weighted_index"] for o in opps]
        self.assertEqual(indices, sorted(indices, reverse=True))
        weights = self.payload["weights"]
        for opp in opps:
            scores = opp["scores"]
            expected = round(20 * sum(scores[k] * weights[k] for k in weights), 1)
            self.assertAlmostEqual(opp["weighted_index"], expected, places=1)
            self.assertTrue(1 <= scores["support"] <= 5)
            self.assertTrue(1 <= opp["confidence"] <= 5)

    def test_top_opportunity_avoids_prohibited_directions(self):
        top = self.payload["opportunities"][0]
        self.assertEqual(top["theme"], "product_friction")
        self.assertEqual(top["weighted_index"], 97.0)
        text = " ".join([
            top["title"], top["hypothesis"], top["mechanism"],
            top["suggested_experiment"], " ".join(top["what_would_need_to_be_true"]),
        ]).lower()
        for prohibited in ("automated reminder", "cash reward", "badge", "points", "change upi"):
            self.assertNotIn(prohibited, text)
        self.assertIn("without changing payment rails", text)


if __name__ == "__main__":
    unittest.main()

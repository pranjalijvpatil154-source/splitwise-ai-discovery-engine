"""Mode 6 evaluation: outcome comparison, custom sets, persistence and bundled benchmark."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _helpers import new_conn, seeded_conn  # noqa: E402

from engine import db, evaluation  # noqa: E402
from engine.evaluation import EvaluationError  # noqa: E402


def ex(eid, text, timing, etype, themes):
    return {"id": eid, "text": text, "gold": {"timing_category": timing, "evidence_type": etype, "themes": themes}}


CUSTOM_EXAMPLES = [
    ex("C1", "I paid him back the same day.", "fast", "first_hand_experience", []),
    ex("C2", "My roommate paid me back within 2 days.", "after_7", "first_hand_experience", ["convenience_and_fewer_transfers"]),
    ex("C3", "We settle up every month.", "periodic", "first_hand_experience", []),
]


class ComparePredictionTests(unittest.TestCase):
    def test_outcome_precedence_error_disagreement_partial_agreement(self):
        gold = {"timing_category": "after_7", "evidence_type": "first_hand_experience", "themes": ["forgetfulness", "social_discomfort"]}

        err = evaluation.compare_prediction(gold, None, "boom")
        self.assertEqual(err["outcome"], "error")
        self.assertEqual(err["error"], "boom")
        self.assertEqual(err["issues"], ["error"])

        agree = evaluation.compare_prediction(gold, {"timing_category": "after_7", "evidence_type": "first_hand_experience", "themes": ["social_discomfort", "forgetfulness"]})
        self.assertEqual(agree["outcome"], "agreement")
        self.assertEqual(agree["theme_overlap"], "exact")
        self.assertEqual(agree["issues"], [])
        self.assertEqual(agree["theme_jaccard"], 1.0)

        partial_type = evaluation.compare_prediction(gold, {"timing_category": "after_7", "evidence_type": "opinion", "themes": ["forgetfulness", "social_discomfort"]})
        self.assertEqual(partial_type["outcome"], "partial")
        self.assertEqual(partial_type["issues"], ["evidence_type"])

        partial_themes = evaluation.compare_prediction(gold, {"timing_category": "after_7", "evidence_type": "first_hand_experience", "themes": ["forgetfulness", "product_friction"]})
        self.assertEqual(partial_themes["outcome"], "partial")
        self.assertEqual(partial_themes["theme_overlap"], "partial")
        self.assertEqual(partial_themes["issues"], ["themes"])
        self.assertEqual(partial_themes["false_positive_themes"], ["product_friction"])
        self.assertEqual(partial_themes["missed_themes"], ["social_discomfort"])
        self.assertEqual(partial_themes["theme_jaccard"], round(1 / 3, 4))

        # A timing miss outranks every other kind of difference.
        disagree = evaluation.compare_prediction(gold, {"timing_category": "within_7", "evidence_type": "opinion", "themes": []})
        self.assertEqual(disagree["outcome"], "disagreement")
        self.assertEqual(disagree["issues"], ["timing_category", "evidence_type", "themes"])
        self.assertEqual(disagree["theme_overlap"], "disjoint")

    def test_empty_theme_sets_match_exactly(self):
        gold = {"timing_category": "unclear", "evidence_type": "opinion", "themes": []}
        pred = {"timing_category": "unclear", "evidence_type": "opinion", "themes": []}
        result = evaluation.compare_prediction(gold, pred)
        self.assertEqual(result["outcome"], "agreement")
        self.assertEqual(result["theme_overlap"], "exact")
        self.assertEqual(result["theme_jaccard"], 1.0)


class ValidationTests(unittest.TestCase):
    def test_normalises_valid_examples_and_aliases(self):
        examples = [
            {
                "text": "  I paid him back the same day.  ",
                "url": "https://example.org/a",
                "platform": "Example forum",
                "title": "Thread A",
                "source_type": "forum_thread",
                "difficulty": "adversarial",
                "human_labels": {
                    "timing_category": "fast",
                    "evidence_type": "first_hand_experience",
                    "themes": "social_discomfort, product_friction",
                    "timing_rationale": "same day",
                    "notes": "n",
                },
            },
            ex("B", "We settle up every month.", "periodic", "first_hand_experience", ["FORGETFULNESS"]),
        ]
        out = evaluation.validate_examples(examples)
        self.assertEqual(len(out), 2)
        first = out[0]
        self.assertEqual(first["id"], "X01")
        self.assertEqual(first["text"], "I paid him back the same day.")
        self.assertEqual(first["source"]["url"], "https://example.org/a")
        self.assertEqual(first["source"]["platform"], "Example forum")
        self.assertEqual(first["human_labels"]["difficulty"], "adversarial")
        self.assertEqual(first["human_labels"]["themes"], ["social_discomfort", "product_friction"])
        self.assertEqual(first["human_labels"]["timing_rationale"], "same day")
        # Unknown difficulty falls back to clear; theme keys are canonicalised and ordered.
        self.assertEqual(out[1]["human_labels"]["difficulty"], "clear")
        self.assertEqual(out[1]["human_labels"]["themes"], ["forgetfulness"])

    def test_rejects_invalid_sets_and_fields(self):
        good_gold = {"timing_category": "fast", "evidence_type": "opinion", "themes": []}
        cases = [
            (None, "non-empty"),
            ([], "non-empty"),
            ([ex(f"X{i}", "Long enough example text.", "fast", "opinion", []) for i in range(101)], "At most 100"),
            (["not an object"], "must be an object"),
            ([{"id": "A", "text": "Long enough text.", "gold": good_gold}, {"id": "A", "text": "Other long text.", "gold": good_gold}], "Duplicate example id"),
            ([{"id": "A", "text": "short", "gold": good_gold}], "too short"),
            ([{"id": "A", "text": "Long enough text.", "gold": good_gold}, {"id": "B", "text": "x" * 12001, "gold": good_gold}], "too long"),
            ([{"id": "A", "text": "Long enough text."}], "human_labels object is required"),
            ([{"id": "A", "text": "Long enough text.", "gold": {"timing_category": "late", "evidence_type": "opinion", "themes": []}}], "timing_category must be"),
            ([{"id": "A", "text": "Long enough text.", "gold": {"timing_category": "fast", "evidence_type": "hearsay", "themes": []}}], "evidence_type must be"),
            ([{"id": "A", "text": "Long enough text.", "gold": {"timing_category": "fast", "evidence_type": "opinion", "themes": ["bogus"]}}], "Unknown theme"),
            ([{"id": "A", "text": "Long enough text.", "gold": {"timing_category": "fast", "evidence_type": "opinion", "themes": 123}}], "themes must be"),
        ]
        for payload, fragment in cases:
            with self.subTest(fragment=fragment):
                with self.assertRaises(EvaluationError) as ctx:
                    evaluation.validate_examples(payload)
                self.assertIn(fragment.lower(), str(ctx.exception).lower())


class CustomEvaluationTests(unittest.TestCase):
    def test_isolated_engine_run_returns_prediction_or_error_per_example(self):
        validated = evaluation.validate_examples([
            ex("C1", "I paid him back the same day.", "fast", "first_hand_experience", []),
            ex("C2", "We settle up every month.", "periodic", "first_hand_experience", []),
        ])
        runs = evaluation.run_engine_isolated(validated, use_llm=False)
        self.assertTrue(runs["C1"]["ok"])
        self.assertEqual(runs["C1"]["prediction"]["timing_category"], "fast")
        self.assertEqual(runs["C1"]["prediction"]["engine_mode"], "heuristic")

    def test_custom_run_metrics_outcomes_and_corrections(self):
        conn = new_conn()
        try:
            result = evaluation.evaluate_custom(conn, CUSTOM_EXAMPLES, use_llm=False, persist=True, labeler="Test Labeler")
            self.assertEqual(result["evaluation_id"], 1)
            self.assertEqual(result["labeler"], "Test Labeler")
            self.assertEqual(result["label_source"], "custom")
            self.assertFalse(result["benchmark"]["is_bundled_benchmark"])
            self.assertEqual(result["benchmark"]["title"], "User-supplied labelled examples")
            metrics = result["metrics"]
            self.assertEqual(metrics["n_examples"], 3)
            self.assertEqual(metrics["outcome_counts"], {"agreement": 1, "partial": 1, "disagreement": 1, "error": 0})
            self.assertEqual(metrics["all_three_fields_exact"], {"correct": 1, "n": 3, "pct": 33.3})
            self.assertEqual(metrics["timing_accuracy"]["correct"], 2)
            self.assertEqual(metrics["evidence_type_accuracy"]["correct"], 3)
            self.assertEqual(metrics["themes_exact_set_accuracy"]["correct"], 1)
            self.assertEqual(result["agreements"], ["C1"])
            self.assertEqual(result["partials"], ["C3"])
            self.assertEqual(result["disagreements"], ["C2"])
            self.assertEqual(result["errors"], [])
            self.assertEqual([c["id"] for c in result["corrected_examples"]], ["C2", "C3"])
            first = result["corrected_examples"][0]
            self.assertEqual(first["outcome"], "disagreement")
            self.assertEqual(first["correction"]["timing_category"], "after_7")
            self.assertIn("Human label is final", first["correction"]["note"])
            self.assertIn("within_7", first["suggested_instruction"])
            # The instruction library keeps its fixed benchmark examples; custom runs flag rules as triggered.
            self.assertTrue(all(i["benchmark_examples"] for i in result["instruction_improvements"] if i["triggered"]))
            triggered = {i["id"] for i in result["instruction_improvements"] if i["triggered"]}
            self.assertIn("II-01", triggered)
            self.assertIn("II-07", triggered)
            self.assertEqual(result["instruction_trigger_counts"], {"timing_category": 1, "evidence_type": 0, "themes": 2, "engine_errors": 0})
        finally:
            conn.close()

    def test_custom_run_does_not_touch_the_corpus(self):
        conn = seeded_conn()
        try:
            before_ev = db.evidence_count(conn)
            before_src = db.source_count(conn)
            evaluation.evaluate_custom(conn, CUSTOM_EXAMPLES, use_llm=False, persist=False)
            self.assertEqual(db.evidence_count(conn), before_ev)
            self.assertEqual(db.source_count(conn), before_src)
            self.assertEqual(conn.execute("SELECT COUNT(*) AS n FROM evaluations").fetchone()["n"], 0)
        finally:
            conn.close()

    def test_evaluate_custom_rejects_bad_examples(self):
        conn = new_conn()
        try:
            with self.assertRaises(EvaluationError):
                evaluation.evaluate_custom(conn, [], use_llm=False)
            self.assertIsNone(evaluation.latest_evaluation(conn))
        finally:
            conn.close()


class BenchmarkTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.conn = seeded_conn()
        cls.result = evaluation.evaluate_benchmark(cls.conn, use_llm=False, persist=True)

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()

    def test_benchmark_file_has_22_examples_and_revised_labels(self):
        bench = evaluation.load_benchmark()
        self.assertEqual(len(bench["examples"]), 22)
        self.assertTrue(bench["metadata"]["held_out"])
        by_id = {e["id"]: e for e in bench["examples"]}
        self.assertEqual(len(by_id), 22)
        # B16 was re-labelled advice -> opinion under the consistent app-store convention.
        self.assertEqual(by_id["B16"]["human_labels"]["evidence_type"], "opinion")
        self.assertEqual(by_id["B16"]["human_labels"]["difficulty"], "adversarial")
        counts = bench["metadata"]["counts"]
        self.assertEqual(counts["by_difficulty"], {"clear": 10, "ambiguous": 5, "adversarial": 7})

    def test_deterministic_benchmark_agreement_is_22_of_22_with_disclosures(self):
        r = self.result
        self.assertTrue(r["benchmark"]["is_bundled_benchmark"])
        self.assertEqual(r["n_examples"] if "n_examples" in r else r["metrics"]["n_examples"], 22)
        m = r["metrics"]
        self.assertEqual(m["timing_accuracy"]["correct"], 22)
        self.assertEqual(m["evidence_type_accuracy"]["correct"], 22)
        self.assertEqual(m["themes_exact_set_accuracy"]["correct"], 22)
        self.assertEqual(m["all_three_fields_exact"], {"correct": 22, "n": 22, "pct": 100.0})
        self.assertEqual(m["outcome_counts"], {"agreement": 22, "partial": 0, "disagreement": 0, "error": 0})
        self.assertEqual(m["timing_accuracy"]["ci95"]["low_pct"], 85.1)
        self.assertEqual(r["corrected_examples"], [])
        self.assertIn("development result (an upper bound)", " ".join(r["caveats"]))
        self.assertIn("single labeler", " ".join(r["caveats"]))
        self.assertIn("regression set", r["corrected_examples_note"])
        self.assertEqual(r["engine_mode"], "deterministic_heuristic")
        self.assertEqual(r["llm_predicted_items"], 0)
        self.assertEqual(r["label_source"], "author_labels")
        self.assertEqual(r["labeler"], evaluation.load_benchmark()["metadata"]["labeler"])
        self.assertEqual(len(r["instruction_improvements"]), 10)
        self.assertTrue(all(i["status"].startswith("keep as instruction") for i in r["instruction_improvements"]))
        # All seven adversarial items are matched and reported as unresolved-risk regression items.
        adv = next(g for g in r["by_difficulty"] if g["key"] == "adversarial")
        self.assertEqual(adv["n"], 7)
        self.assertEqual(adv["outcomes"]["agreement"], 7)

    def test_benchmark_runs_in_isolation_and_never_enters_corpus(self):
        self.assertEqual(db.evidence_count(self.conn), 66)
        self.assertEqual(db.source_count(self.conn), 28)
        self.assertEqual(self.conn.execute("SELECT COUNT(*) AS n FROM sources WHERE url LIKE '%benchmark.invalid%'").fetchone()["n"], 0)

    def test_app_store_context_is_applied_in_isolated_evaluation(self):
        # Without source context the generic analyzer reads these reviews as advice; the
        # isolated evaluator passes source_type=app_store_review, which applies the app-store convention.
        runs = evaluation.run_engine_isolated(evaluation.validate_examples([
            next(e for e in evaluation.load_benchmark()["examples"] if e["id"] == "B16"),
            next(e for e in evaluation.load_benchmark()["examples"] if e["id"] == "B17"),
        ]), use_llm=False)
        self.assertEqual(runs["B16"]["prediction"]["evidence_type"], "opinion")
        self.assertEqual(runs["B17"]["prediction"]["evidence_type"], "opinion")

    def test_latest_semantics_prefer_bundled_benchmark_for_reporting(self):
        conn = new_conn()
        try:
            self.assertIsNone(evaluation.latest_evaluation(conn))
            self.assertIsNone(evaluation.latest_benchmark_evaluation(conn))

            custom1 = evaluation.evaluate_custom(conn, CUSTOM_EXAMPLES[:1], use_llm=False, persist=True, labeler="First custom")
            self.assertEqual(evaluation.latest_evaluation(conn)["evaluation_id"], custom1["evaluation_id"])
            self.assertIsNone(evaluation.latest_benchmark_evaluation(conn))

            bench = evaluation.evaluate_benchmark(conn, use_llm=False, persist=True)
            self.assertEqual(evaluation.latest_evaluation(conn)["evaluation_id"], bench["evaluation_id"])
            self.assertEqual(evaluation.latest_benchmark_evaluation(conn)["evaluation_id"], bench["evaluation_id"])

            custom2 = evaluation.evaluate_custom(conn, CUSTOM_EXAMPLES[:2], use_llm=False, persist=True, labeler="Later custom")
            self.assertGreater(custom2["evaluation_id"], bench["evaluation_id"])
            latest = evaluation.latest_evaluation(conn)
            self.assertEqual(latest["evaluation_id"], custom2["evaluation_id"])
            self.assertEqual(latest["metrics"]["n_examples"], 2)
            # Custom runs never replace the bundled benchmark used by the report.
            bundled = evaluation.latest_benchmark_evaluation(conn)
            self.assertEqual(bundled["evaluation_id"], bench["evaluation_id"])
            self.assertEqual(bundled["metrics"]["n_examples"], 22)
            self.assertTrue(bundled["benchmark"]["is_bundled_benchmark"])

            history = evaluation.list_evaluation_runs(conn)
            self.assertEqual([h["evaluation_id"] for h in history], [custom2["evaluation_id"], bench["evaluation_id"], custom1["evaluation_id"]])
            self.assertEqual([h["is_bundled_benchmark"] for h in history], [False, True, False])
            self.assertEqual(history[0]["labeler"], "Later custom")
            self.assertEqual(history[1]["n_examples"], 22)
            self.assertIn("all_three_fields_exact", history[1])
            self.assertEqual(len(evaluation.list_evaluation_runs(conn, limit=2)), 2)

            summary = evaluation.summarize_evaluation(bundled)
            for key in ("evaluation_id", "is_bundled_benchmark", "n_examples", "timing_accuracy", "outcome_counts", "corrected_examples", "errors"):
                self.assertIn(key, summary)
            self.assertIsNone(evaluation.summarize_evaluation(None))
        finally:
            conn.close()


if __name__ == "__main__":
    unittest.main()

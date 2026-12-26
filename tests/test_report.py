"""Mode 7 research report: 8 sections, appendices, content-type separation, benchmark pinning."""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _helpers import seeded_conn  # noqa: E402

from engine import db, evaluation, report  # noqa: E402

SECTION_IDS = [
    "executive_summary",
    "objective_scope_method",
    "evidence_base",
    "ecosystem_landscape",
    "behavioural_themes",
    "settlement_timing",
    "opportunities",
    "quality_limitations_next",
]
SECTION_TITLES = [
    "Executive Summary",
    "Research Objective, Scope & Method",
    "Evidence Base & Source Ledger",
    "Ecosystem & Method Landscape",
    "Behavioural Themes & Pattern Analysis",
    "Settlement Timing Findings",
    "Opportunity Hypotheses & Prioritisation",
    "AI Quality Evaluation, Limitations & Next Research",
]
ALLOWED_CONTENT_TYPES = {"direct_evidence", "ai_interpretation", "unvalidated_hypothesis", "method"}


class ReportStructureAndPinningTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.conn = seeded_conn()
        cls.bench = evaluation.evaluate_benchmark(cls.conn, use_llm=False, persist=True)
        cls.custom = evaluation.evaluate_custom(
            cls.conn,
            [{"text": "I paid him back the same day.", "gold": {"timing_category": "fast", "evidence_type": "first_hand_experience", "themes": []}}],
            use_llm=False, persist=True, labeler="CUSTOM LABELER UNIQUE",
        )
        cls.report = report.build_report(cls.conn)

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()

    def test_report_has_eight_specified_sections_and_two_appendices(self):
        sections = self.report["sections"]
        self.assertEqual(len(sections), 8)
        self.assertEqual([s["id"] for s in sections], SECTION_IDS)
        self.assertEqual([s["number"] for s in sections], list(range(1, 9)))
        self.assertEqual([s["title"] for s in sections], SECTION_TITLES)
        for section in sections:
            self.assertTrue(section["blocks"], f"section {section['id']} has no blocks")
        appendices = self.report["appendices"]
        self.assertEqual([a["letter"] for a in appendices], ["A", "B"])
        self.assertEqual([a["title"] for a in appendices], ["Source ledger", "Evidence ledger"])
        self.assertEqual(appendices[0]["blocks"][0]["type"], "table")
        self.assertEqual(len(appendices[0]["blocks"][0]["rows"]), 28)
        self.assertEqual(len(appendices[1]["blocks"][0]["rows"]), 66)

    def test_content_type_legend_and_separation_of_evidence_interpretation_and_hypotheses(self):
        legend = self.report["content_type_legend"]
        self.assertEqual([item["key"] for item in legend], ["direct_evidence", "ai_interpretation", "unvalidated_hypothesis", "method"])
        for item in legend:
            self.assertTrue(item["label"])
            self.assertTrue(item["description"])
        seen_block_types = set()
        seen_finding_types = set()
        for section in self.report["sections"]:
            for block in section["blocks"]:
                self.assertIn(block["type"], {"paragraph", "bullets", "findings", "table", "callout", "cards"})
                ctype = block.get("content_type")
                if ctype:
                    self.assertIn(ctype, ALLOWED_CONTENT_TYPES)
                    seen_block_types.add(ctype)
                if block["type"] == "findings":
                    self.assertTrue(block["items"], f"empty findings block in {section['id']}")
                    for finding in block["items"]:
                        self.assertIn(finding.get("content_type"), ALLOWED_CONTENT_TYPES - {"method"})
                        self.assertTrue(finding.get("text"))
                        seen_finding_types.add(finding["content_type"])
                if block["type"] == "table":
                    self.assertTrue(block.get("columns"))
                    for row in block.get("rows", []):
                        self.assertEqual(len(row), len(block["columns"]))
        self.assertEqual(seen_block_types, ALLOWED_CONTENT_TYPES)
        self.assertEqual(seen_finding_types, {"direct_evidence", "ai_interpretation", "unvalidated_hypothesis"})
        # Opportunity callouts, tables and cards are hypothesis material, never direct evidence.
        opp_section = next(s for s in self.report["sections"] if s["id"] == "opportunities")
        card_blocks = [b for b in opp_section["blocks"] if b["type"] == "cards"]
        self.assertEqual(len(card_blocks), 1)
        self.assertEqual(len(card_blocks[0]["cards"]), 9)
        for block in opp_section["blocks"]:
            if block["type"] in ("table", "callout"):
                self.assertEqual(block.get("content_type"), "unvalidated_hypothesis")
        self.assertEqual(opp_section["blocks"][-1]["content_type"], "method")

    def test_every_finding_evidence_and_source_reference_is_traceable(self):
        evidence = {e["id"]: e for e in db.list_evidence(self.conn)}
        sources = {s["id"]: s for s in db.list_sources(self.conn)}
        referenced_evidence = 0
        referenced_sources = 0
        for section in self.report["sections"]:
            for block in section["blocks"]:
                if block["type"] != "findings":
                    continue
                for finding in block["items"]:
                    for eid in finding.get("evidence_ids", []):
                        referenced_evidence += 1
                        self.assertIn(eid, evidence)
                    for src in finding.get("sources", []):
                        referenced_sources += 1
                        self.assertIn(src["id"], sources)
                        self.assertEqual(src["url"], sources[src["id"]]["url"])
                        self.assertTrue(src["url"].startswith("http"))
        self.assertGreater(referenced_evidence, 10)
        self.assertGreater(referenced_sources, 10)

    def test_section_8_is_pinned_to_the_bundled_benchmark_even_after_a_custom_run(self):
        self.assertEqual(self.custom["evaluation_id"], self.bench["evaluation_id"] + 1)
        self.assertEqual(self.report["meta"]["evaluation_id"], self.bench["evaluation_id"])
        self.assertNotEqual(self.report["meta"]["evaluation_id"], self.custom["evaluation_id"])
        self.assertEqual(self.report["headline_stats"]["benchmark_timing_pct"], 100.0)
        sec8 = next(s for s in self.report["sections"] if s["id"] == "quality_limitations_next")
        tables = {b["title"]: b for b in sec8["blocks"] if b["type"] == "table"}
        headline = tables["Headline agreement (denominator = number of labelled examples)"]
        self.assertEqual(headline["rows"][0], ["Settlement timing (primary outcome)", "22/22", "100.0%", "85.1%–100.0%"])
        self.assertEqual(headline["rows"][3][:3], ["All three fields exact (agreement)", "22/22", "100.0%"])
        outcomes = tables["Outcome mix: agreements, partials, disagreements, errors"]
        self.assertEqual(outcomes["rows"][0][1], 22)
        self.assertTrue(all(row[1] == 0 for row in outcomes["rows"][1:]))
        confusion = tables["Timing confusion matrix (rows = human labels, columns = engine predictions)"]
        self.assertEqual(len(confusion["rows"]), 5)
        self.assertTrue(all(confusion["rows"][i][i + 1] == [2, 2, 4, 5, 9][i] for i in range(5)))
        difficulty = tables["Agreement by difficulty tag"]
        self.assertEqual([row[0] for row in difficulty["rows"]], ["clear", "ambiguous", "adversarial"])
        self.assertEqual([row[1] for row in difficulty["rows"]], [10, 5, 7])
        log = tables["Development log: before and after rule revision (same 22 examples)"]
        flat_log = json.dumps(log["rows"])
        for fragment in ("16/22 (72.7%)", "18/22 (81.8%)", "7/22 (31.8%)", "5 agreement / 11 partial / 6 disagreement / 0 errors", "22/22 (100.0%)"):
            self.assertIn(fragment, flat_log)
        # The later custom run must not leak into the report's benchmark section or Markdown.
        sec8_json = json.dumps(sec8)
        self.assertNotIn("CUSTOM LABELER UNIQUE", sec8_json)
        self.assertNotIn("CUSTOM LABELER UNIQUE", self.report["markdown"])
        self.assertNotIn("User-supplied labelled examples", self.report["markdown"])

    def test_required_disclosures_and_next_research_plan_are_present(self):
        sec8 = next(s for s in self.report["sections"] if s["id"] == "quality_limitations_next")
        text = json.dumps(sec8).lower()
        for phrase in (
            "single labeler",
            "inspected during rule development",
            "upper bound",
            "22/22",
            "b16",
            "no inter-annotator agreement",
            "not a representative",
            "no causal identification",
            "cue-based themes are not sentiment- or negation-aware",
        ):
            self.assertIn(phrase, text)
        plan = next(b for b in sec8["blocks"] if b["type"] == "table" and b["title"] == "Next research plan")
        self.assertEqual([row[0] for row in plan["rows"]], ["RQ1", "RQ2", "RQ3", "RQ4", "RQ5", "RQ6", "RQ7"])
        plan_text = json.dumps(plan["rows"]).lower()
        self.assertIn("upi", plan_text)
        self.assertIn("whatsapp", plan_text)
        self.assertIn("cohen", plan_text)

    def test_markdown_render_is_complete_and_consistent(self):
        md = self.report["markdown"]
        self.assertEqual(report.render_report_markdown(self.report), md)
        self.assertGreater(len(md), 20000)
        self.assertIn("# Shared Expenses: Evidence, Patterns and Opportunity Hypotheses", md)
        for i, title in enumerate(SECTION_TITLES, 1):
            self.assertIn(f"## {i}. {title}", md)
        self.assertIn("## Appendix A. Source ledger", md)
        self.assertIn("## Appendix B. Evidence ledger", md)
        for label in ("Direct evidence", "AI interpretation", "Unvalidated hypothesis", "Method / definition"):
            self.assertIn(label, md)
        for phrase in ("single labeler", "inspected during rule development", "upper bound", "22/22"):
            self.assertIn(phrase, md.lower())
        self.assertIn("| --- |", md)
        self.assertIn("https://news.ycombinator.com/item?id=9785083", md)

    def test_report_payload_is_json_serialisable(self):
        encoded = json.dumps(self.report, ensure_ascii=False)
        self.assertGreater(len(encoded), 100000)
        round_trip = json.loads(encoded)
        self.assertEqual(len(round_trip["sections"]), 8)
        self.assertEqual(round_trip["meta"]["evaluation_id"], self.bench["evaluation_id"])


class ReportWithoutSavedEvaluationTests(unittest.TestCase):
    def test_report_runs_bundled_benchmark_transiently_without_saving(self):
        conn = seeded_conn()
        try:
            rep = report.build_report(conn)
            self.assertIsNone(rep["meta"]["evaluation_id"])
            self.assertEqual(rep["headline_stats"]["benchmark_timing_pct"], 100.0)
            self.assertEqual(conn.execute("SELECT COUNT(*) AS n FROM evaluations").fetchone()["n"], 0)
            self.assertIn("22/22", json.dumps(rep["sections"]))
        finally:
            conn.close()

    def test_missing_benchmark_falls_back_to_an_explicit_no_evaluation_message(self):
        conn = seeded_conn()
        try:
            with mock.patch.object(report, "evaluate_benchmark", side_effect=RuntimeError("benchmark unavailable")):
                rep = report.build_report(conn)
            self.assertIsNone(rep["meta"]["evaluation_id"])
            self.assertIsNone(rep["headline_stats"]["benchmark_timing_pct"])
            sec8 = next(s for s in rep["sections"] if s["id"] == "quality_limitations_next")
            self.assertIn("No evaluation is available yet.", json.dumps(sec8))
        finally:
            conn.close()


if __name__ == "__main__":
    unittest.main()

"""Excel (.xlsx) / CSV upload parsing, bulk ingestion and custom-evaluation tests."""

from __future__ import annotations

import io
import sys
import unittest
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _helpers import new_conn  # noqa: E402

from engine import db, evaluation, ingestion, spreadsheet  # noqa: E402
from engine.evaluation import EvaluationError  # noqa: E402
from engine.ingestion import IngestError  # noqa: E402
from engine.spreadsheet import SpreadsheetError  # noqa: E402

MAIN_NS = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
REL_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
PKG_NS = "http://schemas.openxmlformats.org/package/2006/relationships"
PUBLIC_URL = "https://93.184.216.34/sheet/thread-1"
PUBLIC_URL_2 = "https://93.184.216.34/sheet/thread-2"


def zip_parts(parts: dict[str, str | bytes]) -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as zf:
        for name, payload in parts.items():
            zf.writestr(name, payload)
    return buffer.getvalue()


def make_xlsx(sheet_inner: str, *, shared: str | None = None, styles: str | None = None,
              sheet_name: str = "Data", sheet_xml: str | None = None, extra: dict[str, str] | None = None) -> bytes:
    parts: dict[str, str | bytes] = {
        "[Content_Types].xml": (
            '<?xml version="1.0" encoding="UTF-8"?>'
            '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
            '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
            '<Default Extension="xml" ContentType="application/xml"/></Types>'
        ),
        "_rels/.rels": (
            f'<Relationships xmlns="{PKG_NS}"><Relationship Id="rId1" '
            'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" '
            'Target="xl/workbook.xml"/></Relationships>'
        ),
        "xl/workbook.xml": (
            f'<workbook xmlns="{MAIN_NS}" xmlns:r="{REL_NS}"><sheets>'
            f'<sheet name="{sheet_name}" sheetId="1" r:id="rId1"/></sheets></workbook>'
        ),
        "xl/_rels/workbook.xml.rels": (
            f'<Relationships xmlns="{PKG_NS}"><Relationship Id="rId1" '
            'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" '
            'Target="worksheets/sheet1.xml"/></Relationships>'
        ),
        "xl/worksheets/sheet1.xml": sheet_xml if sheet_xml is not None else (
            f'<worksheet xmlns="{MAIN_NS}"><sheetData>{sheet_inner}</sheetData></worksheet>'
        ),
    }
    if shared is not None:
        parts["xl/sharedStrings.xml"] = shared
    if styles is not None:
        parts["xl/styles.xml"] = styles
    if extra:
        parts.update(extra)
    return zip_parts(parts)


class SpreadsheetParserTests(unittest.TestCase):
    def test_build_xlsx_roundtrip_preserves_text_special_characters_and_sheet_name(self):
        rows = [
            ["text", "url"],
            ['He said "hi" & <left> \u2014 caf\u00e9\nsecond line', "https://93.184.216.34/x?a=1&b=2"],
            ["Trailing empty cells", "", ""],
        ]
        data = spreadsheet.build_xlsx(rows, sheet_name="My Sheet")
        parsed = spreadsheet.parse_upload("examples.xlsx", data)
        self.assertEqual(parsed["format"], "xlsx")
        self.assertEqual(parsed["sheet"], "My Sheet")
        self.assertEqual(parsed["filename"], "examples.xlsx")
        self.assertEqual(parsed["rows"][0], ["text", "url"])
        self.assertEqual(parsed["rows"][1], rows[1])
        self.assertEqual(parsed["rows"][2][0], "Trailing empty cells")  # trailing empty cells are not written

    def test_csv_utf8_bom_quotes_newlines_semicolon_cp1252_and_tsv(self):
        text = (
            'text,url,note\r\n'
            '"I said ""hello"", then left",https://93.184.216.34/a,"line one\nline two"\r\n'
            "Second row,https://93.184.216.34/b,plain\r\n\r\n"
        )
        parsed = spreadsheet.parse_upload("comments.csv", b"\xef\xbb\xbf" + text.encode("utf-8"))
        self.assertEqual(parsed["format"], "csv")
        self.assertEqual(parsed["rows"][0], ["text", "url", "note"])
        self.assertEqual(parsed["rows"][1][0], 'I said "hello", then left')
        self.assertEqual(parsed["rows"][1][2], "line one\nline two")
        self.assertEqual(parsed["rows"][2][1], "https://93.184.216.34/b")
        self.assertEqual(len(parsed["rows"]), 3)  # trailing blank row removed

        semicolon = "text;url;context_note\nFirst semicolon row;https://93.184.216.34/a;note one\nSecond semicolon row;https://93.184.216.34/b;note two\n"
        parsed = spreadsheet.parse_upload("semi.csv", semicolon.encode("utf-8"))
        self.assertEqual(len(parsed["rows"][1]), 3)
        self.assertEqual(parsed["rows"][1][2], "note one")

        cp1252 = b"text,note\nCaf\xe9 was fine.,ok\n"
        parsed = spreadsheet.parse_upload("cp1252.csv", cp1252)
        self.assertEqual(parsed["rows"][1][0], "Caf\u00e9 was fine.")

        tsv = "text\turl\nFirst tsv row\thttps://93.184.216.34/a\n"
        parsed = spreadsheet.parse_upload("comments.tsv", tsv.encode("utf-8"))
        self.assertEqual(parsed["format"], "tsv")
        self.assertEqual(parsed["rows"][1], ["First tsv row", "https://93.184.216.34/a"])

    def test_xlsx_shared_strings_inline_strings_numbers_booleans_formulas_dates_and_sparse_rows(self):
        shared = (
            f'<sst xmlns="{MAIN_NS}" count="2" uniqueCount="2">'
            "<si><t>Shared text</t></si>"
            "<si><r><t>Rich </t></r><r><t>text</t></r><rPh sb=\"0\" eb=\"1\"><t>ignored</t></rPh></si>"
            "</sst>"
        )
        styles = (
            f'<styleSheet xmlns="{MAIN_NS}">'
            '<numFmts count="1"><numFmt numFmtId="164" formatCode="yyyy-mm-dd"/></numFmts>'
            '<cellXfs count="3"><xf numFmtId="0"/><xf numFmtId="14"/><xf numFmtId="164"/></cellXfs>'
            "</styleSheet>"
        )
        sheet_inner = (
            '<row r="1">'
            '<c r="A1" t="s"><v>0</v></c>'
            '<c r="B1" t="s"><v>1</v></c>'
            '<c r="C1" t="inlineStr"><is><t>Inline text</t></is></c>'
            '<c r="D1" t="b"><v>1</v></c>'
            '<c r="E1" t="b"><v>0</v></c>'
            "</row>"
            '<row r="3">'
            '<c r="A3"><v>42</v></c>'
            '<c r="B3"><v>3.5</v></c>'
            '<c r="C3" t="str"><f>A3</f><v>formula result</v></c>'
            '<c r="D3" s="1"><v>45292</v></c>'
            '<c r="E3" s="2"><v>45293</v></c>'
            '<c r="F3" t="e"><v>#DIV/0!</v></c>'
            "</row>"
            '<row r="4"><c r="B4"><v>7.0</v></c><c r="H4"><v>9</v></c></row>'
        )
        data = make_xlsx(sheet_inner, shared=shared, styles=styles, sheet_name="Reviews")
        parsed = spreadsheet.parse_upload("types.xlsx", data)
        self.assertEqual(parsed["sheet"], "Reviews")
        self.assertEqual(parsed["rows"][0], ["Shared text", "Rich text", "Inline text", "TRUE", "FALSE"])
        self.assertEqual(parsed["rows"][1], [])
        self.assertEqual(
            parsed["rows"][2],
            ["42", "3.5", "formula result", "2024-01-01", "2024-01-02", "#DIV/0!"],
        )
        self.assertEqual(parsed["rows"][3][1], "7")
        self.assertEqual(parsed["rows"][3][7], "9")
        self.assertEqual(parsed["rows"][3][0], "")

    def test_xlsx_without_workbook_relationships_falls_back_to_first_worksheet(self):
        data = make_xlsx(
            '<row r="1"><c r="A1" t="inlineStr"><is><t>text</t></is></c></row>'
            '<row r="2"><c r="A2" t="inlineStr"><is><t>Hello from a bare worksheet</t></is></c></row>',
            sheet_name="",
        )
        # Remove the workbook rels so the parser must fall back to xl/worksheets/*.xml.
        with zipfile.ZipFile(io.BytesIO(data)) as src:
            parts = {n: src.read(n) for n in src.namelist() if n != "xl/_rels/workbook.xml.rels"}
        parsed = spreadsheet.parse_upload("bare.xlsx", zip_parts(parts))
        self.assertEqual(parsed["rows"][0], ["text"])
        self.assertEqual(parsed["rows"][1], ["Hello from a bare worksheet"])

    def test_rejects_bad_or_unsupported_files(self):
        cases = [
            ("legacy.xls", b"anything", "Legacy .xls"),
            ("broken.xlsx", b"this is not a zip file", "not a valid .xlsx"),
            ("notes.pdf", b"%PDF-1.4", "Unsupported file type"),
            ("", b"text\nhello\n", "filename"),
            ("empty.csv", b"", "empty"),
            ("binary.csv", b"abc\x00def", "binary"),
            ("too-big.csv", b"a" * (spreadsheet.MAX_UPLOAD_BYTES + 1), "too large"),
            ("no-sheet.xlsx", zip_parts({"hello.txt": "hi"}), "no worksheet"),
            ("blank-sheet.xlsx", make_xlsx(""), "empty"),
        ]
        for filename, data, fragment in cases:
            with self.subTest(filename=filename):
                with self.assertRaises(SpreadsheetError) as ctx:
                    spreadsheet.parse_upload(filename, data)
                self.assertIn(fragment.lower(), str(ctx.exception).lower())

    def test_rejects_xml_doctype_oversized_xml_and_excessive_rows_or_columns(self):
        doctype_sheet = (
            f'<?xml version="1.0"?><!DOCTYPE worksheet [<!ENTITY x "y">]>'
            f'<worksheet xmlns="{MAIN_NS}"><sheetData><row r="1"><c r="A1" t="inlineStr"><is><t>&x;</t></is></c></row></sheetData></worksheet>'
        )
        with self.assertRaises(SpreadsheetError) as ctx:
            spreadsheet.parse_upload("doctype.xlsx", make_xlsx("", sheet_xml=doctype_sheet))
        self.assertIn("document type", str(ctx.exception).lower())

        huge_sheet = (
            f'<worksheet xmlns="{MAIN_NS}"><sheetData>'
            + (" " * (spreadsheet.MAX_XML_BYTES + 1000))
            + "</sheetData></worksheet>"
        )
        big = make_xlsx("", sheet_xml=huge_sheet)
        self.assertLess(len(big), spreadsheet.MAX_UPLOAD_BYTES)  # compresses below the upload limit
        with self.assertRaises(SpreadsheetError) as ctx:
            spreadsheet.parse_upload("huge.xlsx", big)
        self.assertIn("too large to parse safely", str(ctx.exception).lower())

        lines = ["text"] + [f"Public excerpt number {i}" for i in range(spreadsheet.MAX_SHEET_ROWS + 1)]
        with self.assertRaises(SpreadsheetError) as ctx:
            spreadsheet.parse_upload("rows.csv", "\n".join(lines).encode("utf-8"))
        self.assertIn("more than 1000", str(ctx.exception).lower())

        xlsx_rows = [["text"]] + [[f"Public excerpt number {i}"] for i in range(spreadsheet.MAX_SHEET_ROWS + 1)]
        with self.assertRaises(SpreadsheetError) as ctx:
            spreadsheet.parse_upload("rows.xlsx", spreadsheet.build_xlsx(xlsx_rows))
        self.assertIn("more than 1000", str(ctx.exception).lower())

        wide = "text," + ",".join(f"c{i}" for i in range(spreadsheet.MAX_SHEET_COLUMNS + 2)) + "\n"
        wide += "hello," + ",".join("x" for _ in range(spreadsheet.MAX_SHEET_COLUMNS + 2)) + "\n"
        with self.assertRaises(SpreadsheetError) as ctx:
            spreadsheet.parse_upload("wide.csv", wide.encode("utf-8"))
        self.assertIn("beyond column", str(ctx.exception).lower())

    def test_xlsx_cell_beyond_column_limit_is_rejected(self):
        col = spreadsheet._col_letter(spreadsheet.MAX_SHEET_COLUMNS + 1)
        sheet_inner = (
            '<row r="1"><c r="A1" t="inlineStr"><is><t>text</t></is></c></row>'
            f'<row r="2"><c r="A2" t="inlineStr"><is><t>Hello there</t></is></c>'
            f'<c r="{col}2" t="inlineStr"><is><t>far right</t></is></c></row>'
        )
        with self.assertRaises(SpreadsheetError) as ctx:
            spreadsheet.parse_upload("wide.xlsx", make_xlsx(sheet_inner))
        self.assertIn("beyond column", str(ctx.exception).lower())


class TableRecordsTests(unittest.TestCase):
    def test_header_normalisation_aliases_ignored_columns_and_blank_rows(self):
        rows = [
            [],
            ["Excerpt", "Source URL", "Independent Experience", "Unknown Col", ""],
            ["First excerpt text", "https://93.184.216.34/a", "yes", "ignored", ""],
            ["", "", "", "", ""],
            ["Second excerpt text", "", "no", "", ""],
        ]
        table = spreadsheet.table_records(rows, spreadsheet.INGEST_ALIASES)
        self.assertEqual(table["header_row"], 2)
        self.assertEqual(table["fields"], ["text", "url", "independent_experience"])
        self.assertEqual(table["ignored_columns"], ["Unknown Col"])
        self.assertEqual(table["blank_rows"], 1)
        self.assertEqual([r["row"] for r in table["records"]], [3, 5])
        self.assertEqual(table["records"][0]["data"], {"text": "First excerpt text", "url": "https://93.184.216.34/a", "independent_experience": "yes"})
        self.assertEqual(table["records"][1]["data"]["url"], "")

    def test_table_errors(self):
        with self.assertRaises(SpreadsheetError) as ctx:
            spreadsheet.table_records([[], ["   "]], spreadsheet.INGEST_ALIASES)
        self.assertIn("empty", str(ctx.exception).lower())
        with self.assertRaises(SpreadsheetError) as ctx:
            spreadsheet.table_records([["mystery", "other"], ["a", "b"]], spreadsheet.INGEST_ALIASES)
        self.assertIn("no recognised column", str(ctx.exception).lower())
        with self.assertRaises(SpreadsheetError) as ctx:
            spreadsheet.table_records([["text", "excerpt"], ["a", "b"]], spreadsheet.INGEST_ALIASES)
        self.assertIn("more than once", str(ctx.exception).lower())


class TemplateTests(unittest.TestCase):
    def test_templates_roundtrip_as_csv_and_xlsx(self):
        for kind, expected_fields in (
            ("ingest", ["text", "url", "title", "platform", "source_type"]),
            ("evaluation", ["id", "text", "timing_category", "evidence_type", "themes"]),
        ):
            for fmt in ("csv", "xlsx"):
                with self.subTest(kind=kind, fmt=fmt):
                    payload, content_type, filename = spreadsheet.template_bytes(kind, fmt)
                    self.assertTrue(filename.endswith("." + fmt))
                    if fmt == "csv":
                        self.assertIsInstance(payload, str)
                        self.assertTrue(payload.startswith("\ufeff"))
                        self.assertIn("text/csv", content_type)
                        raw = payload.encode("utf-8")
                    else:
                        self.assertIsInstance(payload, bytes)
                        self.assertIn("spreadsheetml", content_type)
                        raw = payload
                    parsed = spreadsheet.parse_upload(filename, raw)
                    aliases = spreadsheet.INGEST_ALIASES if kind == "ingest" else spreadsheet.EVALUATION_ALIASES
                    table = spreadsheet.table_records(parsed["rows"], aliases)
                    self.assertEqual(len(table["records"]), 2)
                    for field in expected_fields:
                        self.assertIn(field, table["fields"])
                    self.assertEqual(table["ignored_columns"], [])

    def test_evaluation_template_is_valid_for_evaluation_validation(self):
        payload, _, filename = spreadsheet.template_bytes("evaluation", "xlsx")
        prepared = evaluation.examples_from_spreadsheet(filename, payload)
        self.assertEqual(prepared["row_errors"], [])
        self.assertEqual([ex["id"] for ex in prepared["examples"]], ["T01", "T02"])
        self.assertEqual(prepared["examples"][1]["human_labels"]["themes"], ["social_discomfort"])
        self.assertEqual(prepared["metadata"]["valid_rows"], 2)

    def test_unknown_template_format_is_rejected(self):
        with self.assertRaises(SpreadsheetError):
            spreadsheet.template_bytes("ingest", "pdf")


class IngestSpreadsheetTests(unittest.TestCase):
    def setUp(self):
        self.conn = new_conn()

    def tearDown(self):
        self.conn.close()

    def test_xlsx_upload_ingests_valid_rows_reports_duplicates_and_row_errors(self):
        rows = [
            ["text", "url", "title", "platform", "external_id", "independent_experience", "Notes"],
            ["I paid him back the same day via UPI.", PUBLIC_URL, "Sheet thread", "Example forum", "s-1", "true", "ignored"],
            ["I paid him back the same day via UPI.", PUBLIC_URL, "Sheet thread", "Example forum", "s-1", "true", "ignored"],
            ["short", PUBLIC_URL_2, "Sheet thread", "Example forum", "s-2", "no", ""],
            ["We settle up every month.", "ftp://bad", "Sheet thread", "Example forum", "s-3", "no", ""],
        ]
        data = spreadsheet.build_xlsx(rows, sheet_name="Comments")
        res = ingestion.ingest_spreadsheet(self.conn, "comments.xlsx", data, {}, use_llm=False)
        self.assertEqual(res["filename"], "comments.xlsx")
        self.assertEqual(res["format"], "xlsx")
        self.assertEqual(res["sheet"], "Comments")
        self.assertEqual(res["total"], 4)
        self.assertEqual(res["created"], 1)
        self.assertEqual(res["duplicates"], 1)
        self.assertEqual([e["row"] for e in res["errors"]], [4, 5])
        self.assertIn("too short", res["errors"][0]["error"].lower())
        self.assertIn("http", res["errors"][1]["error"].lower())
        self.assertEqual([r["row"] for r in res["results"]], [2, 3])
        self.assertEqual([r["row"] for r in res["rows"]], [2, 3, 4, 5])
        self.assertEqual([r["status"] for r in res["rows"]], ["created", "duplicate", "error", "error"])
        first = res["rows"][0]
        self.assertEqual(first["evidence_id"], "E001")
        self.assertEqual(first["timing_category"], "fast")
        self.assertEqual(first["evidence_type"], "first_hand_experience")
        self.assertEqual(first["source_id"], "S001")
        self.assertEqual(res["results"][0]["evidence_id"], "E001")
        self.assertIn("timing_category", res["results"][0])
        self.assertIn("themes", res["results"][0])
        self.assertTrue(res["results"][0]["excerpt"])
        self.assertEqual(res["columns"]["recognized"][:5], ["text", "url", "title", "platform", "external_id"])
        self.assertEqual(res["columns"]["ignored"], ["Notes"])
        self.assertIn("1 created", res["message"])
        ev = db.get_evidence(self.conn, "E001")
        source = db.get_source(self.conn, ev["source_id"])
        self.assertEqual(source["title"], "Sheet thread")
        self.assertEqual(source["platform"], "Example forum")
        self.assertTrue(ev["independent_experience"])
        self.assertEqual(db.evidence_count(self.conn), 1)
        self.assertEqual(db.source_count(self.conn), 1)

    def test_defaults_apply_to_blank_cells_and_rows_override_them(self):
        csv_text = (
            "text,independent_experience,platform\n"
            "My roommate paid me back within 2 days.,,Row platform\n"
            "My roommate paid me back after 9 days.,no,Other platform\n"
        )
        defaults = {
            "url": PUBLIC_URL,
            "title": "Default title",
            "platform": "Default platform",
            "source_type": "forum_thread",
            "discussion_id": "default-discussion",
            "independent_experience": True,
            "context_note": "Default context",
            "allow_llm": False,
        }
        res = ingestion.ingest_spreadsheet(self.conn, "defaults.csv", csv_text.encode("utf-8"), defaults, use_llm=False)
        self.assertEqual(res["created"], 2)
        self.assertEqual(res["errors"], [])
        ev1 = db.get_evidence(self.conn, "E001")
        ev2 = db.get_evidence(self.conn, "E002")
        self.assertEqual(ev1["timing_category"], "within_7")
        self.assertEqual(ev2["timing_category"], "after_7")
        self.assertTrue(ev1["independent_experience"])
        self.assertFalse(ev2["independent_experience"])
        self.assertEqual(ev1["discussion_id"], "default-discussion")
        self.assertEqual(ev1["url"], PUBLIC_URL)
        src = db.get_source(self.conn, ev1["source_id"])
        self.assertEqual(src["title"], "Default title")
        self.assertEqual(src["source_type"], "forum_thread")
        self.assertEqual(src["platform"], "Row platform")

    def test_blank_and_invalid_rows_are_reported_with_spreadsheet_row_numbers(self):
        csv_text = (
            "text,url,independent_experience,allow_llm\n"
            "I paid him back the same day via UPI.,https://93.184.216.34/sheet/a,maybe,true\n"
            ",https://93.184.216.34/sheet/b,true,true\n"
            "\n"
            "I paid him back the next day.,https://93.184.216.34/sheet/c,yes,notabool\n"
            "We settle up every month.,,true,true\n"
        )
        res = ingestion.ingest_spreadsheet(self.conn, "errors.csv", csv_text.encode("utf-8"), {}, use_llm=False)
        self.assertEqual(res["total"], 4)
        self.assertEqual(res["created"], 0)
        self.assertEqual(res["blank_rows_skipped"], 1)
        self.assertEqual([e["row"] for e in res["errors"]], [2, 3, 5, 6])
        joined = " | ".join(e["error"].lower() for e in res["errors"])
        self.assertIn("independent_experience must be", joined)
        self.assertIn("too short", joined)
        self.assertIn("allow_llm must be", joined)
        self.assertIn("url is required", joined)
        # Every invalid row, including rows rejected before ingestion (bad booleans),
        # appears in the row-by-row output with an error status.
        self.assertEqual([r["row"] for r in res["rows"]], [2, 3, 5, 6])
        self.assertEqual([r["status"] for r in res["rows"]], ["error", "error", "error", "error"])
        self.assertEqual(res["processed"], 0)
        for row in res["rows"]:
            self.assertEqual(row["message"], row["error"])
            self.assertIsNone(row["evidence_id"])
        self.assertEqual(db.evidence_count(self.conn), 0)

    def test_structural_errors_and_limits(self):
        cases = [
            ("text\nPublic excerpt long enough.\n", {}, "needs a 'url' column"),
            ("url\nhttps://93.184.216.34/a\n", {}, "needs a 'text' column"),
            ("text,url\n", {}, "no data rows"),
            ("notes,other\nhello,world\n", {}, "no recognised column"),
        ]
        for csv_text, defaults, fragment in cases:
            with self.subTest(fragment=fragment):
                with self.assertRaises((IngestError, SpreadsheetError)) as ctx:
                    ingestion.ingest_spreadsheet(self.conn, "bad.csv", csv_text.encode("utf-8"), defaults, use_llm=False)
                self.assertIn(fragment.lower(), str(ctx.exception).lower())
        over = "text,url\n" + "".join(f"Public excerpt number {i},https://93.184.216.34/p/{i}\n" for i in range(ingestion.MAX_BATCH_ITEMS + 1))
        with self.assertRaises(IngestError) as ctx:
            ingestion.ingest_spreadsheet(self.conn, "over.csv", over.encode("utf-8"), {}, use_llm=False)
        self.assertIn("limit is 100", str(ctx.exception).lower())
        with self.assertRaises(SpreadsheetError):
            ingestion.ingest_spreadsheet(self.conn, "bad.xlsx", b"not a zip", {}, use_llm=False)
        self.assertEqual(db.evidence_count(self.conn), 0)


class EvaluationSpreadsheetTests(unittest.TestCase):
    def setUp(self):
        self.conn = new_conn()

    def tearDown(self):
        self.conn.close()

    def test_csv_upload_evaluates_valid_rows_and_lists_invalid_rows(self):
        csv_text = (
            "id,text,timing_category,evidence_type,themes,difficulty,source_url,platform,title,source_type,unknown_col\n"
            "A1,I paid him back the same day via UPI.,fast,first_hand_experience,,clear,https://93.184.216.34/eval/1,Example forum,Thread one,forum_thread,x\n"
            ",\"We settle up every month for rent and utilities.\",periodic,first_hand_experience,\"social_discomfort; forgetfulness\",clear,https://93.184.216.34/eval/2,Example forum,Thread two,forum_thread,y\n"
            ",This row has a bad timing label.,not_a_timing,first_hand_experience,,clear,,,,,\n"
            "A1,This row repeats the first id and should be skipped.,unclear,opinion,,clear,,,,,\n"
            ",This row has an unknown theme.,unclear,opinion,not_a_theme,clear,,,,,\n"
            ",short,unclear,opinion,,clear,,,,,\n"
        )
        res = evaluation.evaluate_custom_spreadsheet(
            self.conn, "labels.csv", csv_text.encode("utf-8"), use_llm=False, labeler="Test Labeler"
        )
        upload = res["upload"]
        self.assertEqual(upload["filename"], "labels.csv")
        self.assertEqual(upload["format"], "csv")
        self.assertEqual(upload["total_rows"], 6)
        self.assertEqual(upload["valid_rows"], 2)
        self.assertEqual(upload["invalid_rows"], 4)
        self.assertEqual([e["row"] for e in upload["row_errors"]], [4, 5, 6, 7])
        joined = " | ".join(e["error"] for e in upload["row_errors"])
        self.assertIn("timing_category must be one of", joined)
        self.assertIn("Duplicate example id 'A1'", joined)
        self.assertIn("Unknown theme 'not_a_theme'", joined)
        self.assertIn("too short", joined)
        self.assertEqual(upload["columns"]["ignored"], ["unknown_col"])
        self.assertEqual(upload["row_by_id"], {"A1": 2, "X01": 3})

        self.assertEqual(res["metrics"]["n_examples"], 2)
        self.assertEqual(res["engine_mode"], "deterministic_heuristic")
        self.assertEqual(res["label_source"], "custom")
        self.assertEqual(res["labeler"], "Test Labeler")
        self.assertFalse(res["benchmark"]["is_bundled_benchmark"])
        self.assertIsNotNone(res["evaluation_id"])
        records = {r["id"]: r for r in res["records"]}
        self.assertEqual(sorted(records), ["A1", "X01"])
        self.assertEqual(records["A1"]["gold"]["timing_category"], "fast")
        self.assertEqual(records["A1"]["gold"]["evidence_type"], "first_hand_experience")
        self.assertEqual(records["A1"]["source"]["url"], "https://93.184.216.34/eval/1")
        self.assertEqual(records["A1"]["source"]["platform"], "Example forum")
        self.assertEqual(records["X01"]["gold"]["timing_category"], "periodic")
        self.assertEqual(records["X01"]["gold"]["themes"], ["social_discomfort", "forgetfulness"])
        self.assertEqual(records["X01"]["difficulty"], "clear")

        latest = evaluation.latest_evaluation(self.conn)
        self.assertEqual(latest["evaluation_id"], res["evaluation_id"])
        self.assertFalse(latest["benchmark"]["is_bundled_benchmark"])
        self.assertEqual(latest["labeler"], "Test Labeler")
        self.assertIsNone(evaluation.latest_benchmark_evaluation(self.conn))

    def test_xlsx_upload_uses_generated_ids_skipping_explicit_ones(self):
        rows = [
            ["id", "text", "timing_category", "evidence_type", "themes"],
            ["X02", "I paid him back the next day via UPI.", "within_7", "first_hand_experience", ""],
            ["", "We usually square up at the end of the month.", "periodic", "first_hand_experience", "group_expectations, convenience_and_fewer_transfers"],
            ["", "The app froze my balance for over a week.", "after_7", "opinion", ""],
        ]
        data = spreadsheet.build_xlsx(rows)
        res = evaluation.evaluate_custom_spreadsheet(self.conn, "labels.xlsx", data, use_llm=False)
        self.assertEqual(res["upload"]["valid_rows"], 3)
        self.assertEqual(res["upload"]["invalid_rows"], 0)
        self.assertEqual(res["upload"]["row_by_id"], {"X02": 2, "X01": 3, "X03": 4})
        self.assertEqual(sorted(r["id"] for r in res["records"]), ["X01", "X02", "X03"])
        by_id = {r["id"]: r for r in res["records"]}
        self.assertEqual(
            by_id["X01"]["gold"]["themes"],
            ["group_expectations", "convenience_and_fewer_transfers"],
        )
        self.assertEqual(res["upload"]["sheet"], "Template")

    def test_all_invalid_rows_missing_columns_and_limits(self):
        all_bad = (
            "text,timing_category,evidence_type,themes\n"
            "A long enough excerpt here.,wrong,opinion,\n"
            "Another long enough excerpt.,fast,opinion,bogus_theme\n"
        )
        with self.assertRaises(EvaluationError) as ctx:
            evaluation.evaluate_custom_spreadsheet(self.conn, "bad.csv", all_bad.encode("utf-8"), use_llm=False)
        self.assertIn("no valid labelled rows", str(ctx.exception).lower())
        self.assertEqual(evaluation.latest_evaluation(self.conn), None)

        with self.assertRaises(EvaluationError) as ctx:
            evaluation.evaluate_custom_spreadsheet(self.conn, "missing.csv", b"text,timing_category\nLong enough excerpt.,fast\n", use_llm=False)
        self.assertIn("missing required column", str(ctx.exception).lower())
        self.assertIn("evidence_type", str(ctx.exception).lower())

        with self.assertRaises(EvaluationError) as ctx:
            evaluation.evaluate_custom_spreadsheet(self.conn, "header.csv", b"text,timing_category,evidence_type\n", use_llm=False)
        self.assertIn("no data rows", str(ctx.exception).lower())

        over = "text,timing_category,evidence_type\n" + "".join(
            f"Long enough excerpt number {i},fast,opinion\n" for i in range(evaluation.MAX_EVAL_EXAMPLES + 1)
        )
        with self.assertRaises(EvaluationError) as ctx:
            evaluation.evaluate_custom_spreadsheet(self.conn, "over.csv", over.encode("utf-8"), use_llm=False)
        self.assertIn("at most 100", str(ctx.exception).lower())
        self.assertEqual(evaluation.latest_evaluation(self.conn), None)


if __name__ == "__main__":
    unittest.main()

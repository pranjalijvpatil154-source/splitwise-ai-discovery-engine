"""Stdlib-only spreadsheet parsing for bulk evidence upload and custom evaluation.

Supports ``.xlsx`` workbooks (first worksheet; ``zipfile`` + ``xml.etree.ElementTree``)
and delimited text files (``.csv`` / ``.tsv``; ``csv`` module). No third-party
dependencies are used, matching the rest of the engine.

The parser returns raw string rows. Column mapping and domain validation live in
the ingestion and evaluation layers, so this module stays a pure file reader plus
a few table/template helpers.
"""

from __future__ import annotations

import csv
import datetime as _dt
import io
import posixpath
import re
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape as _xml_escape, quoteattr as _xml_attr

MAX_UPLOAD_BYTES = 1024 * 1024          # decoded file bytes accepted per upload
MAX_SHEET_ROWS = 1000                   # safety cap on non-empty rows parsed from a file
MAX_SHEET_COLUMNS = 60                  # safety cap on columns per row
MAX_CELL_CHARS = 20000                  # truncate absurdly large cells
MAX_XML_BYTES = 12 * 1024 * 1024        # total uncompressed XML read from one workbook
MAX_ZIP_ENTRIES = 400

SUPPORTED_EXTENSIONS = (".xlsx", ".xlsm", ".csv", ".tsv")
XLSX_CONTENT_TYPE = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
CSV_CONTENT_TYPE = "text/csv; charset=utf-8"


class SpreadsheetError(ValueError):
    """Invalid or unreadable spreadsheet input. Safe to show in the UI."""


# ---------------------------------------------------------------------------
# Small helpers
# ---------------------------------------------------------------------------

def safe_filename(filename: Any) -> str:
    """Return a display-only base filename (never used as a filesystem path)."""
    raw = str(filename or "").replace("\\", "/").split("/")[-1]
    raw = re.sub(r"[\x00-\x1f\x7f]", "", raw).strip()
    return raw[:160]


def normalize_header(value: Any) -> str:
    """Normalise a header cell: lowercase, non-alphanumerics to underscores."""
    text = str(value or "").strip().lower()
    text = re.sub(r"[^a-z0-9]+", "_", text)
    return re.sub(r"_+", "_", text).strip("_")


def _col_letter(index: int) -> str:
    """0-based column index -> Excel column letters (0 -> A, 26 -> AA)."""
    letters = ""
    n = index + 1
    while n > 0:
        n, rem = divmod(n - 1, 26)
        letters = chr(65 + rem) + letters
    return letters


def _col_index_from_ref(ref: str) -> int:
    """'B7' -> 1. Returns 0 for a malformed reference."""
    letters = re.match(r"([A-Za-z]+)", ref or "")
    if not letters:
        return 0
    idx = 0
    for ch in letters.group(1).upper():
        idx = idx * 26 + (ord(ch) - 64)
    return max(0, idx - 1)


def _local(tag: Any) -> str:
    text = str(tag or "")
    return text.rsplit("}", 1)[-1] if "}" in text else text


def _attr(element: ET.Element, local_name: str) -> str:
    for key, value in element.attrib.items():
        if _local(key) == local_name:
            return str(value or "")
    return ""


def _rich_text(container: ET.Element) -> str:
    """Join <t> text from an <si> or <is> element, skipping phonetic runs."""
    parts: list[str] = []
    for child in container:
        name = _local(child.tag)
        if name == "t":
            parts.append(child.text or "")
        elif name == "r":
            for sub in child:
                if _local(sub.tag) == "t":
                    parts.append(sub.text or "")
        # rPh / phoneticPr / rPr are intentionally skipped
    return "".join(parts)


# ---------------------------------------------------------------------------
# XLSX reader
# ---------------------------------------------------------------------------

def _read_xml(zf: zipfile.ZipFile, name: str, budget: dict[str, int]) -> ET.Element:
    try:
        info = zf.getinfo(name)
    except KeyError as exc:
        raise SpreadsheetError(f"The workbook is missing a required part ({name}).") from exc
    remaining = budget["limit"] - budget["used"]
    if remaining <= 0 or info.file_size > remaining:
        raise SpreadsheetError("The workbook is too large to parse safely (uncompressed XML limit exceeded).")
    with zf.open(info) as handle:
        data = handle.read(remaining + 1)
    if len(data) > remaining:
        raise SpreadsheetError("The workbook is too large to parse safely (uncompressed XML limit exceeded).")
    budget["used"] += len(data)
    if b"<!DOCTYPE" in data or b"<!ENTITY" in data:
        raise SpreadsheetError("The workbook contains XML document type declarations, which are not supported.")
    try:
        return ET.fromstring(data)
    except ET.ParseError as exc:
        raise SpreadsheetError(f"The workbook XML could not be parsed ({name}).") from exc


def _shared_strings(zf: zipfile.ZipFile, names: set[str], budget: dict[str, int]) -> list[str]:
    path = "xl/sharedStrings.xml"
    if path not in names:
        return []
    root = _read_xml(zf, path, budget)
    out: list[str] = []
    for child in root:
        if _local(child.tag) == "si":
            out.append(_rich_text(child))
    return out


def _looks_like_date_format(format_code: str) -> bool:
    cleaned = re.sub(r'"[^"]*"', "", str(format_code or "").lower())
    cleaned = re.sub(r"\[[^\]]*\]", "", cleaned)
    return bool(re.search(r"(y{2,}|d{2,})", cleaned)) or (
        "y" in cleaned and ("m" in cleaned or "d" in cleaned)
    )


def _date_style_indexes(zf: zipfile.ZipFile, names: set[str], budget: dict[str, int]) -> set[int]:
    path = "xl/styles.xml"
    if path not in names:
        return set()
    try:
        root = _read_xml(zf, path, budget)
    except SpreadsheetError:
        return set()
    custom_formats: dict[int, str] = {}
    for el in root.iter():
        if _local(el.tag) == "numFmt":
            try:
                custom_formats[int(el.get("numFmtId", ""))] = el.get("formatCode", "")
            except ValueError:
                continue
    builtin_date_ids = set(range(14, 23)) | {45, 46, 47}
    cell_xfs = None
    for child in root:
        if _local(child.tag) == "cellXfs":
            cell_xfs = child
            break
    if cell_xfs is None:
        return set()
    out: set[int] = set()
    for idx, xf in enumerate(el for el in cell_xfs if _local(el.tag) == "xf"):
        try:
            fmt_id = int(xf.get("numFmtId", "0"))
        except ValueError:
            continue
        if fmt_id in builtin_date_ids or (fmt_id in custom_formats and _looks_like_date_format(custom_formats[fmt_id])):
            out.add(idx)
    return out


def _serial_to_date(raw: str) -> str:
    try:
        value = float(raw)
    except (TypeError, ValueError):
        return ""
    if value < 1 or value > 2958465:  # 9999-12-31
        return ""
    days = int(value)
    frac = value - days
    try:
        base = _dt.date(1899, 12, 30) + _dt.timedelta(days=days)
    except OverflowError:
        return ""
    if frac * 86400 >= 1:
        seconds = int(round(frac * 86400))
        if seconds >= 86400:
            base = base + _dt.timedelta(days=1)
            seconds = 0
        hours, rem = divmod(seconds, 3600)
        minutes, secs = divmod(rem, 60)
        return f"{base.isoformat()} {hours:02d}:{minutes:02d}:{secs:02d}"
    return base.isoformat()


def _cell_text(cell: ET.Element, shared: list[str], date_styles: set[int]) -> str:
    ctype = (cell.get("t") or "n").strip()
    value_el = None
    inline_el = None
    for child in cell:
        name = _local(child.tag)
        if name == "v":
            value_el = child
        elif name == "is":
            inline_el = child
    if ctype == "inlineStr":
        return _rich_text(inline_el) if inline_el is not None else ""
    if ctype == "s":
        raw_index = (value_el.text or "").strip() if value_el is not None else ""
        try:
            idx = int(raw_index)
        except ValueError:
            return ""
        return shared[idx] if 0 <= idx < len(shared) else ""
    if ctype == "b":
        if value_el is None:
            return ""
        return "TRUE" if (value_el.text or "").strip() == "1" else "FALSE"
    if ctype in ("str", "e", "d"):
        return (value_el.text or "") if value_el is not None else ""
    # Numeric (default) or unknown cell type.
    if value_el is None or value_el.text is None:
        return ""
    raw = value_el.text.strip()
    if not raw:
        return ""
    style = cell.get("s")
    if style is not None:
        try:
            style_idx = int(style)
        except ValueError:
            style_idx = -1
        if style_idx in date_styles:
            converted = _serial_to_date(raw)
            if converted:
                return converted
    if re.fullmatch(r"-?\d+\.0+", raw):
        raw = raw.split(".", 1)[0]
    return raw


def _first_sheet(zf: zipfile.ZipFile, names: set[str], budget: dict[str, int]) -> tuple[str, str]:
    """Return (worksheet zip path, sheet name) for the first sheet in the workbook."""
    candidates = sorted(
        n for n in names
        if n.lower().startswith("xl/worksheets/") and n.lower().endswith(".xml")
    )
    if "xl/workbook.xml" in names:
        try:
            workbook = _read_xml(zf, "xl/workbook.xml", budget)
        except SpreadsheetError:
            workbook = None
        if workbook is not None:
            sheet_el = next((el for el in workbook.iter() if _local(el.tag) == "sheet"), None)
            if sheet_el is not None:
                sheet_name = sheet_el.get("name", "") or ""
                rel_id = _attr(sheet_el, "id")
                rels_path = "xl/_rels/workbook.xml.rels"
                if rel_id and rels_path in names:
                    try:
                        rels = _read_xml(zf, rels_path, budget)
                    except SpreadsheetError:
                        rels = None
                    if rels is not None:
                        for rel in rels.iter():
                            if _local(rel.tag) != "Relationship" or rel.get("Id") != rel_id:
                                continue
                            target = (rel.get("Target") or "").replace("\\", "/")
                            if not target:
                                continue
                            if target.startswith("/"):
                                resolved = posixpath.normpath(target.lstrip("/"))
                            else:
                                resolved = posixpath.normpath(posixpath.join("xl", target))
                            if resolved in names:
                                return resolved, sheet_name
                # Workbook names the sheet but its target is missing: fall back
                # to the first worksheet part, keeping the name when possible.
                if candidates:
                    return candidates[0], sheet_name
    if candidates:
        return candidates[0], ""
    raise SpreadsheetError("The workbook has no worksheet to read.")


def _read_xlsx(data: bytes, *, max_rows: int, max_columns: int) -> tuple[list[list[str]], str]:
    try:
        zf = zipfile.ZipFile(io.BytesIO(data))
    except (zipfile.BadZipFile, OSError) as exc:
        raise SpreadsheetError(
            "This file is not a valid .xlsx workbook. If it is an older .xls file, save it as .xlsx or .csv and upload again."
        ) from exc
    with zf:
        infos = zf.infolist()
        if len(infos) > MAX_ZIP_ENTRIES:
            raise SpreadsheetError("The workbook contains too many internal parts to parse safely.")
        names = {info.filename for info in infos if not info.is_dir()}
        budget = {"limit": MAX_XML_BYTES, "used": 0}
        shared = _shared_strings(zf, names, budget)
        date_styles = _date_style_indexes(zf, names, budget)
        sheet_path, sheet_name = _first_sheet(zf, names, budget)
        root = _read_xml(zf, sheet_path, budget)
        sheet_data = None
        for child in root:
            if _local(child.tag) == "sheetData":
                sheet_data = child
                break
        if sheet_data is None:
            raise SpreadsheetError("The first worksheet is empty.")
        rows_by_num: dict[int, dict[int, str]] = {}
        next_row = 0
        row_elements = 0
        for row_el in sheet_data:
            if _local(row_el.tag) != "row":
                continue
            row_elements += 1
            if row_elements > max_rows * 2 + 50:
                raise SpreadsheetError(
                    f"The sheet has too many row entries (limit {max_rows} non-empty rows). Split the file into smaller files."
                )
            raw_num = row_el.get("r")
            try:
                row_num = int(raw_num) if raw_num else next_row + 1
            except ValueError:
                row_num = next_row + 1
            if row_num < 1:
                row_num = next_row + 1
            next_row = row_num
            if row_num > max_rows * 5 + 100:
                raise SpreadsheetError(
                    f"The sheet has too many rows (limit {max_rows} non-empty rows). Split the file into smaller files."
                )
            cells: dict[int, str] = {}
            next_col = 0
            for cell in row_el:
                if _local(cell.tag) != "c":
                    continue
                ref = cell.get("r") or ""
                col_idx = _col_index_from_ref(ref) if ref else next_col
                next_col = col_idx + 1
                value = _cell_text(cell, shared, date_styles)
                if not value:
                    continue
                if col_idx >= max_columns:
                    raise SpreadsheetError(
                        f"Row {row_num} has data beyond column {max_columns}; only the first {max_columns} columns are supported."
                    )
                if len(value) > MAX_CELL_CHARS:
                    value = value[:MAX_CELL_CHARS]
                cells[col_idx] = value
            if cells:
                rows_by_num[row_num] = cells
        if not rows_by_num:
            raise SpreadsheetError("The first worksheet is empty.")
        if len(rows_by_num) > max_rows:
            raise SpreadsheetError(
                f"The sheet has more than {max_rows} non-empty rows. Split the file into smaller files."
            )
        last_row = max(rows_by_num)
        rows: list[list[str]] = []
        for row_num in range(1, last_row + 1):
            cells = rows_by_num.get(row_num)
            if not cells:
                rows.append([])
                continue
            width = max(cells) + 1
            rows.append([cells.get(idx, "") for idx in range(width)])
        return rows, sheet_name


# ---------------------------------------------------------------------------
# CSV / TSV reader
# ---------------------------------------------------------------------------

def _decode_text(data: bytes) -> str:
    if b"\x00" in data[:4096]:
        raise SpreadsheetError("This file is binary, not a CSV or Excel workbook. Upload an .xlsx or .csv file.")
    for encoding in ("utf-8-sig", "cp1252", "latin-1"):
        try:
            return data.decode(encoding)
        except UnicodeDecodeError:
            continue
    raise SpreadsheetError("The CSV file could not be decoded as text.")


def _csv_delimiter(text: str, ext: str) -> str:
    if ext == ".tsv":
        return "\t"
    sample_lines = [line for line in text.splitlines() if line.strip()][:20]
    sample = "\n".join(sample_lines)
    if not sample:
        return ","
    try:
        return csv.Sniffer().sniff(sample, delimiters=",;\t|").delimiter
    except csv.Error:
        return ","


def _read_delimited(data: bytes, ext: str, *, max_rows: int) -> list[list[str]]:
    text = _decode_text(data)
    delimiter = _csv_delimiter(text, ext)
    reader = csv.reader(io.StringIO(text, newline=""), delimiter=delimiter)
    rows: list[list[str]] = []
    non_empty = 0
    try:
        for raw_row in reader:
            cells = [str(cell) if cell is not None else "" for cell in raw_row]
            if any(cell.strip() for cell in cells):
                non_empty += 1
                if non_empty > max_rows:
                    raise SpreadsheetError(
                        f"The file has more than {max_rows} non-empty rows. Split it into smaller files."
                    )
            if len(cells) > MAX_SHEET_COLUMNS and any(c.strip() for c in cells[MAX_SHEET_COLUMNS:]):
                raise SpreadsheetError(
                    f"A row has data beyond column {MAX_SHEET_COLUMNS}; only the first {MAX_SHEET_COLUMNS} columns are supported."
                )
            rows.append(cells)
    except csv.Error as exc:
        raise SpreadsheetError(f"The CSV file could not be parsed: {str(exc)[:160]}") from exc
    while rows and not any(cell.strip() for cell in rows[-1]):
        rows.pop()
    return rows


# ---------------------------------------------------------------------------
# Public parser
# ---------------------------------------------------------------------------

def parse_upload(filename: Any, data: bytes, *, max_rows: int = MAX_SHEET_ROWS,
                 max_columns: int = MAX_SHEET_COLUMNS) -> dict[str, Any]:
    """Parse an uploaded .xlsx / .csv / .tsv file into raw string rows.

    Returns ``{filename, format, sheet, rows}``. Raises SpreadsheetError with a
    message that is safe to show in the UI.
    """
    if not isinstance(data, (bytes, bytearray)):
        raise SpreadsheetError("File content must be bytes.")
    data = bytes(data)
    name = safe_filename(filename)
    if not name:
        raise SpreadsheetError("A filename is required so the file type can be determined (for example comments.xlsx or comments.csv).")
    if len(data) == 0:
        raise SpreadsheetError("The uploaded file is empty.")
    if len(data) > MAX_UPLOAD_BYTES:
        raise SpreadsheetError(
            f"File is too large ({len(data):,} bytes; limit {MAX_UPLOAD_BYTES // (1024 * 1024)} MB). Split it into smaller files."
        )
    ext = Path(name).suffix.lower()
    if ext == ".xls":
        raise SpreadsheetError("Legacy .xls workbooks are not supported. Save the file as .xlsx or .csv and upload again.")
    if ext in (".xlsx", ".xlsm"):
        rows, sheet = _read_xlsx(data, max_rows=max_rows, max_columns=max_columns)
        fmt = "xlsx"
    elif ext in (".csv", ".tsv", ".txt"):
        rows = _read_delimited(data, ext, max_rows=max_rows)
        sheet = ""
        fmt = "tsv" if ext == ".tsv" else "csv"
    elif ext == "":
        if data[:2] == b"PK":
            rows, sheet = _read_xlsx(data, max_rows=max_rows, max_columns=max_columns)
            fmt = "xlsx"
        else:
            rows = _read_delimited(data, ".csv", max_rows=max_rows)
            sheet = ""
            fmt = "csv"
    else:
        raise SpreadsheetError(f"Unsupported file type '{ext}'. Upload an .xlsx or .csv file (templates are available in the app).")
    if not rows:
        raise SpreadsheetError("No rows were found in the uploaded file.")
    return {"filename": name, "format": fmt, "sheet": sheet, "rows": rows}


# ---------------------------------------------------------------------------
# Table mapping (header row + records)
# ---------------------------------------------------------------------------

def table_records(rows: list[list[str]], aliases: dict[str, list[str]]) -> dict[str, Any]:
    """Map a raw table onto canonical field names using the first non-empty row as header.

    Returns ``{header_row, fields, ignored_columns, records, blank_rows}`` where
    each record is ``{row, data}`` and ``row`` is the 1-based spreadsheet row number.
    """
    reverse: dict[str, str] = {}
    for canonical, names in aliases.items():
        for alias in [canonical, *names]:
            key = normalize_header(alias)
            if key:
                reverse[key] = canonical
    header_idx = None
    for idx, row in enumerate(rows):
        if any(str(cell).strip() for cell in row):
            header_idx = idx
            break
    if header_idx is None:
        raise SpreadsheetError("The file is empty.")
    header = rows[header_idx]
    column_map: dict[int, str] = {}
    fields: list[str] = []
    ignored: list[str] = []
    for col_idx, raw_name in enumerate(header):
        original = str(raw_name or "").strip()
        if not original:
            continue
        canonical = reverse.get(normalize_header(original))
        if canonical is None:
            ignored.append(original)
            continue
        if canonical in fields:
            raise SpreadsheetError(
                f"Column '{original}' appears more than once in the header row (both map to '{canonical}')."
            )
        fields.append(canonical)
        column_map[col_idx] = canonical
    if not fields:
        raise SpreadsheetError(
            "No recognised column headers were found in the first non-empty row. Check the template for the expected column names."
        )
    records: list[dict[str, Any]] = []
    blank_rows = 0
    for offset, row in enumerate(rows[header_idx + 1:], start=header_idx + 2):
        if not any(str(cell).strip() for cell in row):
            blank_rows += 1
            continue
        data: dict[str, str] = {}
        for canonical in fields:
            data[canonical] = ""
        for col_idx, canonical in column_map.items():
            value = row[col_idx] if col_idx < len(row) else ""
            value = str(value if value is not None else "").strip()
            if len(value) > MAX_CELL_CHARS:
                value = value[:MAX_CELL_CHARS]
            data[canonical] = value
        records.append({"row": offset, "data": data})
    return {
        "header_row": header_idx + 1,
        "fields": fields,
        "ignored_columns": ignored,
        "records": records,
        "blank_rows": blank_rows,
    }


# Column aliases (canonical field -> accepted header spellings). Header matching is
# case-insensitive and treats spaces, hyphens and punctuation as underscores.
INGEST_ALIASES: dict[str, list[str]] = {
    "text": ["text", "excerpt", "comment", "review", "quote", "content", "evidence", "body"],
    "url": ["url", "source_url", "public_url", "link", "page_url"],
    "title": ["title", "source_title", "page_title"],
    "platform": ["platform", "site", "source_platform"],
    "source_type": ["source_type"],
    "source_id": ["source_id"],
    "discussion_id": ["discussion_id", "discussion", "thread_id"],
    "external_id": ["external_id", "comment_id", "review_id"],
    "author": ["author", "author_handle", "username", "handle"],
    "independent_experience": ["independent_experience", "independent"],
    "context_note": ["context_note", "context", "curator_note", "curator_context"],
    "allow_llm": ["allow_llm", "use_llm"],
    "published_date": ["published_date", "date"],
    "source_notes": ["source_notes"],
}

EVALUATION_ALIASES: dict[str, list[str]] = {
    "id": ["id", "example_id"],
    "text": ["text", "excerpt", "comment", "review", "quote", "content", "evidence", "body"],
    "timing_category": ["timing_category", "timing", "expected_timing", "gold_timing"],
    "evidence_type": ["evidence_type", "expected_evidence_type", "gold_evidence_type"],
    "themes": ["themes", "theme", "expected_themes", "gold_themes", "behavioural_themes", "behavioral_themes"],
    "timing_rationale": ["timing_rationale"],
    "evidence_type_rationale": ["evidence_type_rationale"],
    "theme_rationale": ["theme_rationale"],
    "difficulty": ["difficulty"],
    "notes": ["notes", "note"],
    "url": ["url", "source_url", "public_url", "link"],
    "platform": ["platform", "site"],
    "title": ["title", "source_title"],
    "source_type": ["source_type"],
    "source_key": ["source_key"],
    "published_date": ["published_date", "date"],
    "external_id": ["external_id"],
}


# ---------------------------------------------------------------------------
# Templates
# ---------------------------------------------------------------------------

INGEST_TEMPLATE_HEADERS = [
    "text", "url", "title", "platform", "source_type", "author",
    "discussion_id", "external_id", "independent_experience", "context_note",
]
INGEST_TEMPLATE_ROWS = [
    INGEST_TEMPLATE_HEADERS,
    [
        "We split the holiday apartment between four of us. I paid the booking, and everyone sent me their share by UPI the same evening.",
        "https://example.org/public-discussion/trip-apartment",
        "Example public thread: splitting a holiday apartment",
        "Example forum",
        "forum_thread",
        "example-public-handle",
        "trip-apartment",
        "c1",
        "true",
        "Illustrative row: replace it with a real public excerpt and its URL.",
    ],
    [
        "My roommates and I keep a shared spreadsheet for rent and utilities and settle up at the end of every month.",
        "https://example.org/public-discussion/shared-spreadsheet",
        "Example public thread: shared spreadsheet for rent",
        "Example forum",
        "forum_thread",
        "example-public-handle",
        "shared-spreadsheet",
        "c2",
        "true",
        "Illustrative row: replace it with a real public excerpt and its URL.",
    ],
]

EVALUATION_TEMPLATE_HEADERS = [
    "id", "text", "timing_category", "evidence_type", "themes",
    "timing_rationale", "evidence_type_rationale", "theme_rationale",
    "difficulty", "notes", "source_url", "platform", "title", "source_type",
]
EVALUATION_TEMPLATE_ROWS = [
    EVALUATION_TEMPLATE_HEADERS,
    [
        "T01",
        "I just ask everyone to send me their share on the spot before we leave the restaurant, and nobody minds.",
        "fast",
        "first_hand_experience",
        "",
        "Paid on the spot = 0 days.",
        "The author describes their own practice.",
        "A neutral tactic; no problem is stated.",
        "clear",
        "",
        "https://example.com/thread/1",
        "Example forum",
        "Splitting dinner with friends",
        "forum_thread",
    ],
    [
        "T02",
        "I hate asking my friends for money after I pay for dinner, so I usually wait until the end of the month to bring it up.",
        "periodic",
        "first_hand_experience",
        "social_discomfort",
        "Waiting until the end of the month is a deliberate recurring rhythm.",
        "First-person account of the author's own habit.",
        "The author states social discomfort about requesting repayment.",
        "clear",
        "",
        "https://example.com/thread/2",
        "Example forum",
        "Asking friends to pay you back",
        "forum_thread",
    ],
]


def build_csv(rows: list[list[Any]]) -> str:
    """Render rows as CSV text with a UTF-8 BOM so Excel opens it cleanly."""
    buffer = io.StringIO(newline="")
    writer = csv.writer(buffer, lineterminator="\r\n")
    for row in rows:
        writer.writerow(["" if cell is None else str(cell) for cell in row])
    return "\ufeff" + buffer.getvalue()


def _zip_add(zf: zipfile.ZipFile, name: str, payload: str) -> None:
    info = zipfile.ZipInfo(name, date_time=(2024, 1, 1, 0, 0, 0))
    info.compress_type = zipfile.ZIP_DEFLATED
    info.external_attr = 0o600 << 16
    zf.writestr(info, payload.encode("utf-8"))


def build_xlsx(rows: list[list[Any]], *, sheet_name: str = "Template") -> bytes:
    """Build a minimal, valid .xlsx workbook using inline strings (stdlib only)."""
    safe_sheet = re.sub(r"[\[\]:*?/\\]", " ", str(sheet_name or "Sheet1")).strip()[:31] or "Sheet1"
    sheet_rows: list[str] = []
    for r_idx, row in enumerate(rows, start=1):
        cells: list[str] = []
        for c_idx, cell in enumerate(row):
            if cell is None:
                continue
            text = str(cell)
            if text == "":
                continue
            ref = f"{_col_letter(c_idx)}{r_idx}"
            cells.append(
                f'<c r="{ref}" t="inlineStr"><is><t xml:space="preserve">{_xml_escape(text)}</t></is></c>'
            )
        sheet_rows.append(f'<row r="{r_idx}">{"".join(cells)}</row>')

    main_ns = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
    rel_ns = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
    pkg_rel_ns = "http://schemas.openxmlformats.org/package/2006/relationships"
    content_types = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
        '<Override PartName="/xl/worksheets/sheet1.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
        "</Types>"
    )
    root_rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        f'<Relationships xmlns="{pkg_rel_ns}">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>'
        "</Relationships>"
    )
    workbook = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        f'<workbook xmlns="{main_ns}" xmlns:r="{rel_ns}">'
        f'<sheets><sheet name={_xml_attr(safe_sheet)} sheetId="1" r:id="rId1"/></sheets>'
        "</workbook>"
    )
    workbook_rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        f'<Relationships xmlns="{pkg_rel_ns}">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet1.xml"/>'
        "</Relationships>"
    )
    worksheet = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        f'<worksheet xmlns="{main_ns}"><sheetData>{"".join(sheet_rows)}</sheetData></worksheet>'
    )
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as zf:
        _zip_add(zf, "[Content_Types].xml", content_types)
        _zip_add(zf, "_rels/.rels", root_rels)
        _zip_add(zf, "xl/workbook.xml", workbook)
        _zip_add(zf, "xl/_rels/workbook.xml.rels", workbook_rels)
        _zip_add(zf, "xl/worksheets/sheet1.xml", worksheet)
    return buffer.getvalue()


def template_bytes(kind: str, fmt: str) -> tuple[bytes | str, str, str]:
    """Return (payload, content_type, download_filename) for a CSV or XLSX template."""
    if kind == "ingest":
        rows = INGEST_TEMPLATE_ROWS
        stem = "ingest-evidence-template"
    else:
        rows = EVALUATION_TEMPLATE_ROWS
        stem = "evaluation-examples-template"
    fmt_norm = str(fmt or "xlsx").strip().lower()
    if fmt_norm == "csv":
        return build_csv(rows), CSV_CONTENT_TYPE, f"{stem}.csv"
    if fmt_norm == "xlsx":
        sheet = "Evidence upload" if kind == "ingest" else "Labelled examples"
        return build_xlsx(rows, sheet_name=sheet), XLSX_CONTENT_TYPE, f"{stem}.xlsx"
    raise SpreadsheetError("Template format must be 'xlsx' or 'csv'.")

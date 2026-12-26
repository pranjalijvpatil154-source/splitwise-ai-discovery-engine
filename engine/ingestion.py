"""Evidence ingestion: single comments, batches and guarded public-URL fetching."""

from __future__ import annotations

import ipaddress
import re
import socket
import urllib.error
import urllib.request
from html.parser import HTMLParser
from typing import Any
from urllib.parse import urlparse

from . import db, spreadsheet
from .analyzer import analyze_text
from .config import EVIDENCE_TYPES, SOURCE_TYPES
from .llm import provider_status, refine_with_llm
from .utils import author_key, clean_text, sha256_hex, truncate, utc_now, today

MAX_TEXT_CHARS = 12000
MIN_TEXT_CHARS = 8
MAX_BATCH_ITEMS = 100
URL_FETCH_TIMEOUT = 12
URL_MAX_BYTES = 1_500_000
URL_ANALYSIS_CHARS = 6000
URL_UA = "SharedExpenseDiscoveryEngine/0.1 (public research; respects robots and rate limits)"


class IngestError(ValueError):
    """Raised for invalid user input. The message is safe to show in the UI."""


# ---------------------------------------------------------------------------
# Analysis wrapper (deterministic + optional validated LLM)
# ---------------------------------------------------------------------------

def analyze_evidence(text: str, context: dict[str, Any] | None = None, *, use_llm: bool = True) -> dict[str, Any]:
    """Analyse one text. Deterministic analysis is always computed first."""
    context = context or {}
    deterministic = analyze_text(text, context)
    result = dict(deterministic)
    result["engine_mode"] = "heuristic"
    result["llm_meta"] = None
    if not use_llm:
        return result
    status = provider_status()
    if not status["configured"]:
        return result
    merged, meta = refine_with_llm(text, deterministic, context)
    if merged is not None and meta.get("used"):
        merged["engine_mode"] = "llm"
        merged["llm_meta"] = {
            "provider": meta.get("provider", ""),
            "model": meta.get("model", ""),
            "validation": meta.get("validation") or {},
        }
        return merged
    # Fallback to the deterministic result, keeping the reason inspectable.
    result["llm_meta"] = {
        "provider": meta.get("provider", ""),
        "model": meta.get("model", ""),
        "fallback": True,
        "reason": meta.get("error", "LLM refinement unavailable."),
    }
    return result


def build_evidence_item(
    analysis: dict[str, Any],
    *,
    source_id: str,
    url: str,
    external_id: str = "",
    discussion_id: str = "",
    author_key_value: str = "",
    independent_experience: bool = False,
) -> dict[str, Any]:
    """Map an analysis result onto evidence columns (auto and final labels)."""
    auto = dict(analysis)
    auto.pop("llm_meta", None)
    return {
        "source_id": source_id,
        "url": url,
        "external_id": external_id,
        "discussion_id": discussion_id,
        "author_key": author_key_value,
        "independent_experience": bool(independent_experience),
        "excerpt": analysis.get("_excerpt", ""),
        "segment": analysis.get("segment", "unknown"),
        "segments": analysis.get("segments", []),
        "role": analysis.get("role", "unknown"),
        "roles": analysis.get("roles", []),
        "actual_behaviour": analysis.get("actual_behaviour", "Not stated"),
        "behaviour_basis": analysis.get("behaviour_basis", ""),
        "timing_category": analysis.get("timing_category", "unclear"),
        "timing_label": analysis.get("timing_label", ""),
        "timing_days_min": analysis.get("timing_days_min"),
        "timing_days_max": analysis.get("timing_days_max"),
        "timing_evidence": analysis.get("timing_evidence", ""),
        "timing_basis": analysis.get("timing_basis", ""),
        "timing_confidence": analysis.get("timing_confidence", ""),
        "unsettled": bool(analysis.get("unsettled")),
        "vague_delay": bool(analysis.get("vague_delay")),
        "cycle_hint": analysis.get("cycle_hint", ""),
        "explicit_reason": analysis.get("explicit_reason", "Not stated"),
        "workaround": analysis.get("workaround", "Not stated"),
        "problems": analysis.get("problems", []),
        "themes": analysis.get("themes", []),
        "theme_labels": analysis.get("theme_labels", []),
        "theme_evidence": analysis.get("theme_evidence", {}),
        "methods": analysis.get("methods", []),
        "evidence_type": analysis.get("evidence_type", "unknown"),
        "evidence_type_label": analysis.get("evidence_type_label", ""),
        "evidence_type_basis": analysis.get("evidence_type_basis", ""),
        "auto_json": auto,
        "engine_mode": analysis.get("engine_mode", "heuristic"),
        "confidence": analysis.get("confidence", 0),
        "ai_summary": analysis.get("ai_summary", ""),
    }


# ---------------------------------------------------------------------------
# URL helpers & SSRF guards
# ---------------------------------------------------------------------------

def _is_public_ip(ip_text: str) -> bool:
    try:
        ip = ipaddress.ip_address(ip_text)
    except ValueError:
        return False
    if isinstance(ip, ipaddress.IPv6Address) and ip.ipv4_mapped is not None:
        ip = ip.ipv4_mapped
    return bool(ip.is_global) and not (
        ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_multicast
        or ip.is_reserved or ip.is_unspecified
    )


def validate_public_url(url: str) -> str:
    """Validate and normalise a public http(s) URL. Raises IngestError if unsafe."""
    raw = (url or "").strip()
    if not raw:
        raise IngestError("A public source URL is required for traceability.")
    if len(raw) > 2048:
        raise IngestError("URL is too long (limit 2048 characters).")
    try:
        parsed = urlparse(raw)
    except ValueError as exc:
        raise IngestError("URL could not be parsed.") from exc
    if parsed.scheme.lower() not in ("http", "https"):
        raise IngestError("Only public http:// or https:// URLs are supported.")
    if parsed.username or parsed.password:
        raise IngestError("URLs containing credentials are not allowed.")
    host = (parsed.hostname or "").strip().lower().rstrip(".")
    if not host:
        raise IngestError("URL has no hostname.")
    if host == "localhost" or host.endswith((".localhost", ".local", ".internal", ".home.arpa", ".lan")):
        raise IngestError("Local or private hostnames are not allowed (public sources only).")
    try:
        port = parsed.port or (443 if parsed.scheme.lower() == "https" else 80)
    except ValueError as exc:
        raise IngestError("URL has an invalid port.") from exc
    if port not in (80, 443):
        raise IngestError("Only standard web ports (80 and 443) are allowed.")
    # Literal IP address?
    try:
        ipaddress.ip_address(host.strip("[]"))
        if not _is_public_ip(host.strip("[]")):
            raise IngestError("Private, loopback or reserved IP addresses are not allowed.")
    except ValueError:
        # Hostname: resolve and check every returned address.
        try:
            infos = socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)
        except socket.gaierror as exc:
            raise IngestError("The URL hostname could not be resolved.") from exc
        if not infos:
            raise IngestError("The URL hostname could not be resolved.")
        addresses = {info[4][0] for info in infos}
        if any(not _is_public_ip(addr) for addr in addresses):
            raise IngestError("The URL resolves to a private, loopback or reserved address.")
    # Strip fragment; keep query (may be needed for article identity).
    cleaned = parsed._replace(fragment="", scheme=parsed.scheme.lower(), netloc=parsed.netloc.lower())
    return cleaned.geturl()


class _SafeRedirectHandler(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):  # type: ignore[override]
        try:
            validate_public_url(newurl)
        except IngestError as exc:
            raise IngestError(f"Redirect blocked: {exc}") from exc
        return super().redirect_request(req, fp, code, msg, headers, newurl)


class _PageExtractor(HTMLParser):
    """Small tolerant HTML → text extractor (no third-party dependencies)."""

    SKIP = {"script", "style", "noscript", "svg", "template", "nav", "footer", "header", "aside", "form", "button", "select", "iframe", "canvas"}
    BLOCK = {"p", "div", "li", "blockquote", "h1", "h2", "h3", "h4", "h5", "h6", "tr", "section", "article", "pre", "br", "ul", "ol", "table"}

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self.title_parts: list[str] = []
        self._skip_depth = 0
        self._in_title = False
        self._in_head = False

    def handle_starttag(self, tag: str, attrs) -> None:
        tag = tag.lower()
        if tag == "head":
            self._in_head = True
        elif tag == "title":
            self._in_title = True
        if tag in self.SKIP:
            self._skip_depth += 1
        if tag in self.BLOCK and self._skip_depth == 0:
            self.parts.append("\n")

    def handle_startendtag(self, tag: str, attrs) -> None:
        if tag.lower() in ("br", "hr"):
            if self._skip_depth == 0:
                self.parts.append("\n")

    def handle_endtag(self, tag: str) -> None:
        tag = tag.lower()
        if tag == "title":
            self._in_title = False
        elif tag == "head":
            self._in_head = False
        if tag in self.SKIP and self._skip_depth > 0:
            self._skip_depth -= 1
        if tag in self.BLOCK and self._skip_depth == 0:
            self.parts.append("\n")

    def handle_data(self, data: str) -> None:
        if self._in_title:
            self.title_parts.append(data)
            return
        if self._skip_depth > 0 or self._in_head:
            return
        self.parts.append(data)


def extract_page_text(html_text: str, max_chars: int = URL_ANALYSIS_CHARS) -> tuple[str, str]:
    """Return (title, main_text) from raw HTML."""
    parser = _PageExtractor()
    try:
        parser.feed(html_text or "")
        parser.close()
    except Exception:
        # Fall back to a crude tag strip if the parser meets malformed markup.
        text = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", html_text or "", flags=re.I | re.S)
        text = re.sub(r"<[^>]+>", "\n", text)
        return "", clean_text(text)[:max_chars]
    raw_text = "".join(parser.parts)
    lines = [re.sub(r"[ \t\r\f\v]+", " ", line).strip() for line in raw_text.split("\n")]
    lines = [line for line in lines if line]
    text = "\n".join(lines)
    text = re.sub(r"\n{3,}", "\n\n", text).strip()
    title = clean_text("".join(parser.title_parts))
    title = re.sub(r"\s+", " ", title)[:200]
    return title, text[:max_chars]


def fetch_public_url(url: str) -> dict[str, Any]:
    """Fetch a public HTML/text page with SSRF guards. Raises IngestError on failure."""
    safe_url = validate_public_url(url)
    opener = urllib.request.build_opener(_SafeRedirectHandler())
    req = urllib.request.Request(safe_url, headers={"User-Agent": URL_UA, "Accept": "text/html,application/xhtml+xml,text/plain;q=0.9"})
    try:
        with opener.open(req, timeout=URL_FETCH_TIMEOUT) as resp:
            final_url = resp.geturl()
            # Validate the final URL as well (defence in depth after redirects).
            validate_public_url(final_url)
            content_type = (resp.headers.get("Content-Type") or "").split(";")[0].strip().lower()
            charset = resp.headers.get_content_charset() or "utf-8"
            raw = resp.read(URL_MAX_BYTES + 1)
    except IngestError:
        raise
    except urllib.error.HTTPError as exc:
        raise IngestError(f"The page returned HTTP {exc.code}; it could not be fetched.") from exc
    except urllib.error.URLError as exc:
        raise IngestError(f"The page could not be fetched: {str(exc.reason)[:160]}") from exc
    except Exception as exc:
        raise IngestError(f"The page could not be fetched: {type(exc).__name__}") from exc

    if content_type and content_type not in ("text/html", "application/xhtml+xml", "text/plain"):
        raise IngestError(f"Unsupported content type '{content_type}'. Only public HTML or plain-text pages are supported.")
    truncated_download = len(raw) > URL_MAX_BYTES
    raw = raw[:URL_MAX_BYTES]
    try:
        decoded = raw.decode(charset, errors="replace")
    except LookupError:
        decoded = raw.decode("utf-8", errors="replace")

    if content_type == "text/plain":
        title = ""
        text = clean_text(decoded)
    else:
        title, text = extract_page_text(decoded)
    if len(text) < 80:
        raise IngestError("Not enough readable text could be extracted from the page (it may require login or JavaScript).")
    return {
        "requested_url": safe_url,
        "url": final_url,
        "title": title,
        "text": text,
        "available_text_chars": len(text),
        "truncated": truncated_download or len(text) > URL_ANALYSIS_CHARS,
        "content_type": content_type or "text/html",
        "fetched_at": utc_now(),
    }


# ---------------------------------------------------------------------------
# Ingestion
# ---------------------------------------------------------------------------

def _as_bool(value: Any, default: bool = False) -> bool:
    if value is None or value == "":
        return default
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)):
        return bool(value)
    return str(value).strip().lower() in ("1", "true", "yes", "on", "y")


def _source_platform(url: str, platform: str = "") -> str:
    if platform:
        return platform.strip()[:120]
    host = (urlparse(url).hostname or "").lower()
    return host[4:] if host.startswith("www.") else host


def ingest_evidence(conn, payload: dict[str, Any], *, use_llm: bool | None = None) -> dict[str, Any]:
    """Ingest one evidence item. `use_llm=None` defers to payload['allow_llm']."""
    if not isinstance(payload, dict):
        raise IngestError("Evidence payload must be an object.")
    text = clean_text(payload.get("text") or "")
    if len(text) < MIN_TEXT_CHARS:
        raise IngestError(f"Text is too short (minimum {MIN_TEXT_CHARS} characters).")
    if len(text) > MAX_TEXT_CHARS:
        raise IngestError(f"Text is too long ({len(text)} characters; limit {MAX_TEXT_CHARS}).")

    raw_url = (payload.get("url") or "").strip()
    if not raw_url:
        raise IngestError("A public source URL is required for traceability.")
    try:
        safe_url = validate_public_url(raw_url)
    except IngestError:
        # Traceability URLs still have to be valid public web addresses.
        raise

    allow_llm = _as_bool(payload.get("allow_llm"), True) if use_llm is None else bool(use_llm)

    source_id = str(payload.get("source_id") or "").strip()
    source = db.get_source(conn, source_id) if source_id else None
    if source_id and not source:
        raise IngestError(f"Source '{source_id}' does not exist.")
    if not source:
        source = db.find_source_by_url(conn, safe_url)
    if not source:
        source_type = str(payload.get("source_type") or "manual").strip().lower()
        if source_type not in SOURCE_TYPES:
            raise IngestError(f"Unknown source_type '{source_type}'.")
        title = clean_text(payload.get("title") or "")[:200] or _source_platform(safe_url, str(payload.get("platform") or ""))
        source = db.upsert_source(conn, {
            "url": safe_url,
            "title": title,
            "platform": _source_platform(safe_url, str(payload.get("platform") or "")),
            "published_date": str(payload.get("published_date") or "")[:40],
            "source_type": source_type,
            "notes": clean_text(payload.get("source_notes") or "")[:1000],
            "retrieval_url": str(payload.get("retrieval_url") or "")[:2048],
            "public_source": True,
        })

    platform = source.get("platform") or _source_platform(source["url"])
    external_id = str(payload.get("external_id") or "").strip()[:120]
    discussion_id = str(payload.get("discussion_id") or "").strip()[:160]
    if not discussion_id:
        # Conservative default: submissions from the same source thread count as one discussion.
        discussion_id = f"src-{source['id']}"
    author_raw = str(payload.get("author") or "").strip()
    akey = str(payload.get("author_key") or "").strip()[:40]
    if not akey and author_raw:
        akey = author_key(platform, author_raw)  # raw handles are never stored
    independent = _as_bool(payload.get("independent_experience"), False)
    if not akey and independent:
        # Independent first-hand experiences need a stable identity key for dedupe/counting.
        akey = author_key(platform or "manual", f"anon::{source['id']}::{external_id or sha256_hex(text)[:12]}")

    context: dict[str, Any] = {
        "source_type": source.get("source_type", ""),
        "platform": platform,
        "evidence_type_hint": payload.get("evidence_type_hint") or None,
        "curation_note": clean_text(payload.get("context_note") or "")[:400],
    }
    analysis = analyze_evidence(text, context, use_llm=allow_llm)
    analysis["_excerpt"] = text
    item = build_evidence_item(
        analysis,
        source_id=source["id"],
        url=safe_url,
        external_id=external_id,
        discussion_id=discussion_id,
        author_key_value=akey,
        independent_experience=independent,
    )
    row, created = db.insert_evidence(conn, item)
    return {
        "created": created,
        "duplicate": not created,
        "evidence": row,
        "source": db.get_source(conn, row["source_id"]),
        "engine_mode": row.get("engine_mode", "heuristic"),
        "llm": analysis.get("llm_meta"),
        "message": "Evidence ingested." if created else "An identical evidence item already exists; existing record returned unchanged.",
    }


def ingest_batch(conn, items: list[dict[str, Any]], *, use_llm: bool | None = None) -> dict[str, Any]:
    if not isinstance(items, list) or not items:
        raise IngestError("Batch must be a non-empty JSON array of evidence objects.")
    if len(items) > MAX_BATCH_ITEMS:
        raise IngestError(f"Batch is limited to {MAX_BATCH_ITEMS} items per request.")
    results: list[dict[str, Any]] = []
    errors: list[dict[str, Any]] = []
    created = duplicates = 0
    for idx, payload in enumerate(items):
        try:
            if use_llm is not None and isinstance(payload, dict) and "allow_llm" not in payload:
                payload = {**payload, "allow_llm": use_llm}
            res = ingest_evidence(conn, payload)
            created += 1 if res["created"] else 0
            duplicates += 1 if res["duplicate"] else 0
            ev = res["evidence"]
            results.append({
                "index": idx,
                "created": res["created"],
                "duplicate": res["duplicate"],
                "evidence_id": ev["id"],
                "source_id": ev["source_id"],
                "engine_mode": res["engine_mode"],
                "timing_category": ev.get("timing_category"),
                "evidence_type": ev.get("evidence_type"),
                "themes": list(ev.get("themes") or []),
                "excerpt": truncate(ev.get("excerpt") or "", 240),
                "message": res["message"],
            })
        except IngestError as exc:
            errors.append({"index": idx, "error": str(exc)})
        except Exception as exc:  # keep processing the rest of the batch
            errors.append({"index": idx, "error": f"Unexpected error: {type(exc).__name__}"})
    return {
        "total": len(items),
        "created": created,
        "duplicates": duplicates,
        "errors": errors,
        "results": results,
    }


def _strict_bool(value: Any, default: bool, field_label: str) -> bool:
    """Parse a spreadsheet boolean cell; blank cells fall back to the default."""
    if value is None:
        return default
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)):
        return bool(value)
    text = str(value).strip().lower()
    if text == "":
        return default
    if text in ("1", "true", "yes", "y", "on", "t"):
        return True
    if text in ("0", "false", "no", "n", "off", "f"):
        return False
    raise ValueError(f"{field_label} must be true/false, yes/no or 1/0 (found '{str(value).strip()[:40]}').")


def ingest_spreadsheet(conn, filename: str, data: bytes, defaults: dict[str, Any] | None = None,
                       *, use_llm: bool | None = None) -> dict[str, Any]:
    """Parse an uploaded .xlsx/.csv file and ingest each data row as one evidence item.

    Columns: ``text`` (required) and ``url`` (required per row unless a default URL
    is supplied), plus the optional per-item fields accepted by ``ingest_evidence``.
    Blank cells fall back to the supplied defaults. Invalid rows are reported with
    their spreadsheet row number; the remaining rows are still processed.
    """
    defaults = defaults if isinstance(defaults, dict) else {}
    parsed = spreadsheet.parse_upload(filename, data)
    table = spreadsheet.table_records(parsed["rows"], spreadsheet.INGEST_ALIASES)
    fields = set(table["fields"])
    if "text" not in fields:
        raise IngestError(
            "The spreadsheet needs a 'text' column with one public excerpt per row. Download the template to see the expected columns."
        )
    default_url = str(defaults.get("url") or "").strip()
    if "url" not in fields and not default_url:
        raise IngestError(
            "The spreadsheet needs a 'url' column with a public source link for each row, or enter a default source URL before uploading."
        )
    records = table["records"]
    if not records:
        raise IngestError("The spreadsheet has a header row but no data rows.")
    if len(records) > MAX_BATCH_ITEMS:
        raise IngestError(
            f"The spreadsheet has {len(records)} data rows; the limit is {MAX_BATCH_ITEMS} per upload. Split it into smaller files."
        )

    def _default_text(key: str) -> str:
        return str(defaults.get(key) or "").strip()

    default_independent = _as_bool(defaults.get("independent_experience"), False)
    default_allow_llm = _as_bool(defaults.get("allow_llm"), True)
    default_source_type = _default_text("source_type").lower() or "manual"

    items: list[dict[str, Any]] = []
    item_rows: list[int] = []
    pre_errors: list[dict[str, Any]] = []
    for record in records:
        row_num = record["row"]
        cells = record["data"]
        try:
            independent = _strict_bool(cells.get("independent_experience", ""), default_independent, "independent_experience")
            allow_llm_row = _strict_bool(cells.get("allow_llm", ""), default_allow_llm, "allow_llm")
        except ValueError as exc:
            pre_errors.append({"row": row_num, "error": str(exc)})
            continue
        items.append({
            "text": cells.get("text", ""),
            "url": cells.get("url") or default_url,
            "title": cells.get("title") or _default_text("title"),
            "platform": cells.get("platform") or _default_text("platform"),
            "source_type": cells.get("source_type") or default_source_type,
            "source_id": cells.get("source_id") or _default_text("source_id"),
            "discussion_id": cells.get("discussion_id") or _default_text("discussion_id"),
            "external_id": cells.get("external_id", ""),
            "author": cells.get("author", ""),
            "independent_experience": independent,
            "allow_llm": allow_llm_row,
            "context_note": cells.get("context_note") or _default_text("context_note"),
            "published_date": cells.get("published_date", ""),
            "source_notes": cells.get("source_notes", ""),
        })
        item_rows.append(row_num)

    if items:
        batch = ingest_batch(conn, items, use_llm=use_llm)
    else:
        batch = {"total": 0, "created": 0, "duplicates": 0, "errors": [], "results": []}

    results: list[dict[str, Any]] = []
    row_outputs: list[dict[str, Any]] = []
    for res in batch["results"]:
        row_num = item_rows[res["index"]]
        enriched = {**res, "row": row_num}
        results.append(enriched)
        row_outputs.append({
            "row": row_num,
            "status": "created" if res["created"] else "duplicate",
            "evidence_id": res["evidence_id"],
            "source_id": res["source_id"],
            "engine_mode": res["engine_mode"],
            "timing_category": res.get("timing_category"),
            "evidence_type": res.get("evidence_type"),
            "themes": res.get("themes") or [],
            "excerpt": res.get("excerpt") or "",
            "message": res["message"],
        })
    errors: list[dict[str, Any]] = list(pre_errors)
    for err in pre_errors:
        row_outputs.append({
            "row": err["row"],
            "status": "error",
            "evidence_id": None,
            "source_id": None,
            "engine_mode": "",
            "timing_category": None,
            "evidence_type": None,
            "themes": [],
            "excerpt": "",
            "message": err["error"],
            "error": err["error"],
        })
    for err in batch["errors"]:
        row_num = item_rows[err["index"]]
        errors.append({"index": err["index"], "row": row_num, "error": err["error"]})
        row_outputs.append({
            "row": row_num,
            "status": "error",
            "evidence_id": None,
            "source_id": None,
            "engine_mode": "",
            "timing_category": None,
            "evidence_type": None,
            "themes": [],
            "excerpt": "",
            "message": err["error"],
            "error": err["error"],
        })
    errors.sort(key=lambda e: e["row"])
    row_outputs.sort(key=lambda r: r["row"])
    message = (
        f"Spreadsheet processed: {batch['created']} created, {batch['duplicates']} duplicate(s), "
        f"{len(errors)} error(s) from {len(records)} data row(s)."
    )
    return {
        "filename": parsed["filename"],
        "format": parsed["format"],
        "sheet": parsed["sheet"],
        "total": len(records),
        "processed": len(results),
        "created": batch["created"],
        "duplicates": batch["duplicates"],
        "errors": errors,
        "results": results,
        "rows": row_outputs,
        "columns": {"recognized": table["fields"], "ignored": table["ignored_columns"]},
        "blank_rows_skipped": table["blank_rows"],
        "message": message,
    }


def ingest_public_url(conn, url: str, *, allow_llm: bool = True) -> dict[str, Any]:
    """Fetch a public page, store it as a source, and analyse its extracted main text."""
    fetched = fetch_public_url(url)
    notes = (
        f"Page text fetched from a public URL on {today()}. Extracted main text (first {URL_ANALYSIS_CHARS} characters) "
        "was analysed as ONE page-level evidence item. It is not a verified first-person account unless the text says so."
    )
    source = db.upsert_source(conn, {
        "url": fetched["url"],
        "retrieval_url": fetched["requested_url"] if fetched["requested_url"] != fetched["url"] else "",
        "platform": _source_platform(fetched["url"]),
        "title": fetched["title"] or _source_platform(fetched["url"]),
        "source_type": "public_url",
        "notes": notes,
        "public_source": True,
    })
    payload = {
        "text": fetched["text"],
        "url": fetched["url"],
        "source_id": source["id"],
        "external_id": f"page-{sha256_hex(fetched['text'])[:10]}",
        "discussion_id": f"url-{sha256_hex(fetched['url'])[:12]}",
        "independent_experience": False,
        "allow_llm": allow_llm,
        "context_note": "Automatically extracted page text; may mix several authors or boilerplate.",
    }
    result = ingest_evidence(conn, payload)
    result["fetch"] = {
        "requested_url": fetched["requested_url"],
        "url": fetched["url"],
        "title": fetched["title"],
        "text_chars_analysed": len(fetched["text"]),
        "truncated": fetched["truncated"],
        "content_type": fetched["content_type"],
        "preview": truncate(fetched["text"], 280),
    }
    return result

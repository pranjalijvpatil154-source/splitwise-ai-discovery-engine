"""HTTP server and JSON API for the Shared Expense AI Discovery Engine (stdlib only).

The server exposes a small same-origin JSON API for the single-page app in ``web/``
and serves its static files. Every request opens its own short-lived SQLite
connection; writes are small and infrequent, so SQLite's own locking is sufficient.

Run with ``py app.py`` (or ``py -m engine.server``).
"""

from __future__ import annotations

import argparse
import base64
import binascii
import json
import mimetypes
import os
import re
import sys
import traceback
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, unquote, urlparse

from . import db, evaluation, report, seed, spreadsheet
from .config import (
    APP_NAME,
    APP_TAGLINE,
    EVIDENCE_TYPES,
    METHOD_GROUPS,
    OBJECTIVE,
    ROLES,
    SEGMENTS,
    SEVEN_DAY_LIMIT,
    SOURCE_TYPES,
    THEMES,
    THEME_ORDER,
    TIMING_CATEGORIES,
    TIMING_ORDER,
)
from .evaluation import (
    EvaluationError,
    evaluate_benchmark,
    evaluate_custom,
    evaluate_custom_spreadsheet,
    latest_benchmark_evaluation,
    latest_evaluation,
    list_evaluation_runs,
    load_benchmark,
    summarize_evaluation,
)
from .ingestion import (
    MAX_BATCH_ITEMS,
    MAX_TEXT_CHARS,
    MIN_TEXT_CHARS,
    IngestError,
    ingest_batch,
    ingest_evidence,
    ingest_public_url,
    ingest_spreadsheet,
)
from .spreadsheet import SpreadsheetError
from .llm import provider_status
from .opportunities import build_opportunities
from .patterns import build_patterns
from .utils import utc_now

ROOT = Path(__file__).resolve().parents[1]
WEB_DIR = ROOT / "web"
APP_VERSION = "1.0.0"
MAX_BODY_BYTES = 2 * 1024 * 1024
MAX_ID_LENGTH = 40

CONSTRAINTS = [
    "No automated debtor reminders or nudges",
    "No monetary incentives, rewards or gamification",
    "No changes to UPI or payment mechanisms",
    "No private, logged-in or paywalled sources; no exposure of personal financial information",
]

CSP = (
    "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; "
    "img-src 'self' data:; connect-src 'self'; font-src 'self'; object-src 'none'; "
    "base-uri 'none'; frame-ancestors 'none'; form-action 'self'"
)

STATIC_TYPES = {
    ".html": "text/html; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".js": "application/javascript; charset=utf-8",
    ".mjs": "application/javascript; charset=utf-8",
    ".json": "application/json; charset=utf-8",
    ".svg": "image/svg+xml; charset=utf-8",
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".webp": "image/webp",
    ".ico": "image/x-icon",
    ".txt": "text/plain; charset=utf-8",
    ".woff2": "font/woff2",
}
# Explicit mapping above wins; mimetypes is only a fallback for unlisted extensions.
ALLOWED_STATIC_EXTENSIONS = set(STATIC_TYPES)

EVIDENCE_ID_RE = re.compile(r"^[A-Za-z0-9_-]{1,40}$")


class ApiError(Exception):
    """An error with an HTTP status that is safe to show to the browser."""

    def __init__(self, status: int, message: str, *, details: Any = None, headers: dict[str, str] | None = None):
        super().__init__(message)
        self.status = status
        self.message = message
        self.details = details
        self.headers = headers or {}


# ---------------------------------------------------------------------------
# Payload builders
# ---------------------------------------------------------------------------

def _first(query: dict[str, list[str]], key: str, default: str = "") -> str:
    values = query.get(key) or []
    return values[0] if values else default


def _as_query_bool(value: str) -> bool:
    return str(value or "").strip().lower() in ("1", "true", "yes", "on")


def decode_upload_payload(payload: Any) -> tuple[str, bytes]:
    """Validate a JSON file-upload envelope and decode its base64 content.

    Envelope: ``{"filename": "comments.xlsx", "content_base64": "..."}``.
    Raises ApiError with a UI-safe message.
    """
    if not isinstance(payload, dict):
        raise ApiError(400, "Upload payload must be a JSON object with 'filename' and 'content_base64'.")
    filename = payload.get("filename")
    if not isinstance(filename, str) or not filename.strip():
        raise ApiError(400, "A filename is required (for example comments.xlsx or comments.csv).")
    if len(filename) > 200:
        raise ApiError(400, "Filename is too long (limit 200 characters).")
    content = payload.get("content_base64")
    if not isinstance(content, str) or not content.strip():
        raise ApiError(400, "content_base64 is required (the file bytes encoded as base64).")
    cleaned = content.strip()
    if cleaned.startswith("data:") and "," in cleaned:
        cleaned = cleaned.split(",", 1)[1]
    cleaned = re.sub(r"\s+", "", cleaned)
    if len(cleaned) > (spreadsheet.MAX_UPLOAD_BYTES * 4 // 3) + 16:
        raise ApiError(413, f"File is too large (limit {spreadsheet.MAX_UPLOAD_BYTES // (1024 * 1024)} MB).")
    try:
        data = base64.b64decode(cleaned, validate=True)
    except (binascii.Error, ValueError) as exc:
        raise ApiError(400, "content_base64 is not valid base64 data.") from exc
    if len(data) > spreadsheet.MAX_UPLOAD_BYTES:
        raise ApiError(413, f"File is too large (limit {spreadsheet.MAX_UPLOAD_BYTES // (1024 * 1024)} MB).")
    if not data:
        raise ApiError(400, "The uploaded file is empty.")
    return filename.strip(), data


def _benchmark_info() -> dict[str, Any] | None:
    try:
        bench = load_benchmark()
    except EvaluationError:
        return None
    meta = bench.get("metadata") or {}
    return {
        "title": meta.get("title", ""),
        "version": meta.get("version", ""),
        "description": meta.get("description", ""),
        "labeler": meta.get("labeler", ""),
        "label_notes": meta.get("label_notes") or [],
        "timing_definition": meta.get("timing_definition", ""),
        "count": len(bench["examples"]),
    }


def build_meta(conn) -> dict[str, Any]:
    return {
        "app": {
            "name": APP_NAME,
            "tagline": APP_TAGLINE,
            "objective": OBJECTIVE,
            "version": APP_VERSION,
            "seven_day_limit": SEVEN_DAY_LIMIT,
        },
        "timing_categories": [{"key": key, **TIMING_CATEGORIES[key]} for key in TIMING_ORDER],
        "timing_order": list(TIMING_ORDER),
        "themes": [{"key": key, **THEMES[key]} for key in THEME_ORDER],
        "theme_order": list(THEME_ORDER),
        "evidence_types": [{"key": key, "label": label} for key, label in EVIDENCE_TYPES.items()],
        "roles": [{"key": key, "label": label} for key, label in ROLES.items()],
        "segments": [{"key": key, "label": label} for key, label in SEGMENTS.items()],
        "source_types": [{"key": key, "label": label} for key, label in SOURCE_TYPES.items()],
        "method_groups": METHOD_GROUPS,
        "provider": provider_status(),
        "benchmark": _benchmark_info(),
        "limits": {
            "max_text_chars": MAX_TEXT_CHARS,
            "min_text_chars": MIN_TEXT_CHARS,
            "max_batch_items": MAX_BATCH_ITEMS,
            "max_eval_examples": evaluation.MAX_EVAL_EXAMPLES,
            "max_body_bytes": MAX_BODY_BYTES,
            "max_upload_bytes": spreadsheet.MAX_UPLOAD_BYTES,
            "upload_extensions": [".xlsx", ".csv", ".tsv"],
        },
        "constraints": CONSTRAINTS,
        "counts": {
            "evidence": db.evidence_count(conn),
            "sources": db.source_count(conn),
        },
    }


def _platform_mix(evidence: list[dict[str, Any]], sources: list[dict[str, Any]]) -> list[dict[str, Any]]:
    by_id = {s["id"]: s for s in sources}
    rows: dict[str, dict[str, Any]] = {}
    for src in sources:
        platform = src.get("platform") or "Unknown"
        rows.setdefault(platform, {"platform": platform, "sources": 0, "evidence": 0})
        rows[platform]["sources"] += 1
    for item in evidence:
        platform = (by_id.get(item["source_id"]) or {}).get("platform") or "Unknown"
        rows.setdefault(platform, {"platform": platform, "sources": 0, "evidence": 0})
        rows[platform]["evidence"] += 1
    return sorted(rows.values(), key=lambda r: (-r["evidence"], r["platform"]))


def _theme_card(pattern: dict[str, Any]) -> dict[str, Any]:
    quotes = pattern.get("theme_evidence_quotes") or []
    return {
        "rank": pattern.get("rank"),
        "theme": pattern["theme"],
        "label": pattern["label"],
        "story_name": pattern["story_name"],
        "problem": pattern["problem"],
        "interpretation": pattern["interpretation"],
        "support": pattern["support"],
        "evidence_strength": pattern["evidence_strength"],
        "timing_mix": pattern["timing_mix"],
        "top_segments": pattern["top_segments"],
        "methods_mentioned": pattern["methods_mentioned"][:4],
        "quote": quotes[0] if quotes else None,
        "counter_example_count": len(pattern.get("counter_examples_or_nuance") or []),
        "unanswered_questions": pattern.get("unanswered_questions") or [],
        "evidence_ids": pattern["evidence_ids"],
        "source_ids": pattern["source_ids"],
        "source_count": len(pattern["source_ids"]),
    }


def _opportunity_card(opp: dict[str, Any]) -> dict[str, Any]:
    sup = opp["evidence_support"]
    return {
        "rank": opp["rank"],
        "id": opp["id"],
        "theme": opp["theme"],
        "theme_label": opp["theme_label"],
        "title": opp["title"],
        "hypothesis": opp["hypothesis"],
        "weighted_index": opp["weighted_index"],
        "confidence": opp["confidence"],
        "scores": opp["scores"],
        "support_units": sup["support_units"],
        "evidence_items": sup["evidence_items"],
        "first_hand_units": sup["first_hand_units"],
        "source_count": sup["source_count"],
        "constraint_note": opp["constraint_check"]["note"],
        "evidence_ids": opp["evidence_ids"],
        "source_ids": opp["source_ids"],
    }


def build_dashboard(conn) -> dict[str, Any]:
    evidence = db.list_evidence(conn)
    sources = db.list_sources(conn)
    patterns = build_patterns(conn)
    opps = build_opportunities(conn)
    latest = latest_evaluation(conn)
    latest_bench = latest_benchmark_evaluation(conn)
    landscape = patterns["landscape"]
    return {
        "generated_at": utc_now(),
        "app": {"name": APP_NAME, "tagline": APP_TAGLINE, "objective": OBJECTIVE, "version": APP_VERSION},
        "provider": provider_status(),
        "corpus": patterns["corpus"],
        "support_method": patterns["support_method"],
        "timing_distribution": patterns["timing_distribution"],
        "themes": [_theme_card(p) for p in patterns["theme_patterns"]],
        "themes_total": len(patterns["theme_patterns"]),
        "opportunities": [_opportunity_card(o) for o in opps["opportunities"][:4]],
        "opportunities_total": len(opps["opportunities"]),
        "opportunity_disclaimer": opps["disclaimer"],
        "evaluation": summarize_evaluation(latest),
        "benchmark_evaluation": summarize_evaluation(latest_bench),
        "source_mix": _platform_mix(evidence, sources),
        "evidence_type_mix": landscape["evidence_types"],
        "segment_mix": landscape["segments"],
        "method_group_mix": [
            {"group": g["group"], "label": g["label"], "method_count": g["method_count"], "mention_count": g["mention_count"]}
            for g in landscape["methods"]
        ],
        "method_mentions_total": landscape["method_mentions_total"],
        "contradictions": patterns["contradictions_and_nuance"],
        "caveats": patterns["caveats"],
        "constraints": CONSTRAINTS,
    }


def list_evidence_payload(conn, query: dict[str, list[str]]) -> dict[str, Any]:
    timing = _first(query, "timing").strip()
    theme = _first(query, "theme").strip()
    segment = _first(query, "segment").strip()
    evidence_type = _first(query, "evidence_type").strip()
    source_id = _first(query, "source_id").strip()
    q = _first(query, "q").strip()[:200]
    human_only = _as_query_bool(_first(query, "human_only"))

    if timing and timing not in TIMING_CATEGORIES:
        raise ApiError(400, f"Unknown timing filter '{timing}'. Allowed: {', '.join(TIMING_ORDER)}.")
    if theme and theme not in THEMES:
        raise ApiError(400, f"Unknown theme filter '{theme}'.")
    if segment and segment not in SEGMENTS:
        raise ApiError(400, f"Unknown segment filter '{segment}'.")
    if evidence_type and evidence_type not in EVIDENCE_TYPES:
        raise ApiError(400, f"Unknown evidence_type filter '{evidence_type}'.")
    if source_id and len(source_id) > 60:
        raise ApiError(400, "source_id filter is too long.")

    items = db.list_evidence(
        conn,
        timing=timing,
        theme=theme,
        segment=segment,
        evidence_type=evidence_type,
        source_id=source_id,
        q=q,
        human_only=human_only,
    )
    return {
        "total": db.evidence_count(conn),
        "count": len(items),
        "filters": {
            "timing": timing,
            "theme": theme,
            "segment": segment,
            "evidence_type": evidence_type,
            "source_id": source_id,
            "q": q,
            "human_only": human_only,
        },
        "items": items,
    }


def _validate_evidence_patch(payload: Any) -> dict[str, Any]:
    if not isinstance(payload, dict):
        raise ApiError(400, "Patch body must be a JSON object.")
    editable = ("timing_category", "evidence_type", "themes", "role", "segment", "independent_experience", "human_notes")
    unknown = sorted(set(payload.keys()) - set(editable))
    if unknown:
        raise ApiError(
            400,
            f"Field(s) cannot be edited here: {', '.join(unknown)}. Editable fields: {', '.join(editable)}.",
        )
    patch: dict[str, Any] = {}
    if "timing_category" in payload:
        value = payload["timing_category"]
        if not isinstance(value, str) or value not in TIMING_CATEGORIES:
            raise ApiError(400, f"timing_category must be one of: {', '.join(TIMING_ORDER)}.")
        patch["timing_category"] = value
    if "evidence_type" in payload:
        value = payload["evidence_type"]
        if not isinstance(value, str) or value not in EVIDENCE_TYPES:
            raise ApiError(400, f"evidence_type must be one of: {', '.join(EVIDENCE_TYPES)}.")
        patch["evidence_type"] = value
    if "role" in payload:
        value = payload["role"]
        if not isinstance(value, str) or value not in ROLES:
            raise ApiError(400, f"role must be one of: {', '.join(ROLES)}.")
        patch["role"] = value
    if "segment" in payload:
        value = payload["segment"]
        if not isinstance(value, str) or value not in SEGMENTS:
            raise ApiError(400, f"segment must be one of: {', '.join(SEGMENTS)}.")
        patch["segment"] = value
    if "themes" in payload:
        value = payload["themes"]
        if not isinstance(value, list):
            raise ApiError(400, "themes must be a JSON array of theme keys.")
        cleaned: list[str] = []
        for item in value:
            if not isinstance(item, str) or item not in THEMES:
                raise ApiError(400, f"Unknown theme '{item}'. Allowed: {', '.join(THEME_ORDER)}.")
            if item not in cleaned:
                cleaned.append(item)
        patch["themes"] = [t for t in THEME_ORDER if t in cleaned]
    if "independent_experience" in payload:
        value = payload["independent_experience"]
        if not isinstance(value, bool):
            raise ApiError(400, "independent_experience must be true or false.")
        patch["independent_experience"] = value
    if "human_notes" in payload:
        value = payload["human_notes"]
        if value is None:
            value = ""
        if not isinstance(value, str):
            raise ApiError(400, "human_notes must be a string.")
        if len(value) > 1000:
            raise ApiError(400, "human_notes is limited to 1000 characters.")
        patch["human_notes"] = value
    if not patch:
        raise ApiError(400, "No editable fields were supplied.")
    return patch


def _get_evidence_or_404(conn, evidence_id: str) -> tuple[dict[str, Any], dict[str, Any] | None]:
    if not EVIDENCE_ID_RE.match(evidence_id or ""):
        raise ApiError(400, "Invalid evidence id.")
    row = db.get_evidence(conn, evidence_id)
    if not row:
        raise ApiError(404, f"Evidence item '{evidence_id}' was not found.")
    return row, db.get_source(conn, row["source_id"])


def build_export(conn) -> dict[str, Any]:
    rep = report.build_report(conn)
    return {
        "exported_at": utc_now(),
        "app": {
            "name": APP_NAME,
            "tagline": APP_TAGLINE,
            "objective": OBJECTIVE,
            "version": APP_VERSION,
        },
        "provider": provider_status(),
        "constraints": CONSTRAINTS,
        "sources": db.list_sources(conn),
        "evidence": db.list_evidence(conn),
        "patterns": build_patterns(conn),
        "opportunities": build_opportunities(conn),
        "evaluation_runs": list_evaluation_runs(conn, limit=100),
        "latest_evaluation": latest_evaluation(conn),
        "latest_benchmark_evaluation": latest_benchmark_evaluation(conn),
        "report": rep,
    }


# ---------------------------------------------------------------------------
# HTTP handler
# ---------------------------------------------------------------------------

class EngineHandler(BaseHTTPRequestHandler):
    server_version = f"SharedExpenseEngine/{APP_VERSION}"
    sys_version = ""
    protocol_version = "HTTP/1.1"

    # ---- logging -----------------------------------------------------------
    def log_message(self, fmt: str, *args: Any) -> None:  # noqa: A003
        if getattr(self.server, "quiet", False):
            return
        try:
            sys.stderr.write(f"[{self.log_date_time_string()}] {self.address_string()} {fmt % args}\n")
        except Exception:
            pass

    # ---- response helpers --------------------------------------------------
    def _send(self, status: int, body: bytes, content_type: str, *, cache: str = "no-store",
              extra: dict[str, str] | None = None) -> None:
        try:
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", cache)
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("X-Frame-Options", "DENY")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header("Content-Security-Policy", CSP)
            self.send_header("Connection", "close")
            for key, value in (extra or {}).items():
                self.send_header(key, value)
            self.end_headers()
            if self.command != "HEAD" and body:
                self.wfile.write(body)
        finally:
            self.close_connection = True

    def _send_json(self, status: int, payload: Any, *, extra: dict[str, str] | None = None) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self._send(status, body, "application/json; charset=utf-8", extra=extra)

    def _send_text(self, status: int, text: str, content_type: str, *, extra: dict[str, str] | None = None,
                   cache: str = "no-store") -> None:
        self._send(status, text.encode("utf-8"), content_type, cache=cache, extra=extra)

    # ---- request helpers ---------------------------------------------------
    def _body_length(self, *, allow_missing: bool) -> int:
        header = self.headers.get("Content-Length")
        if header is None or header == "":
            if allow_missing:
                return 0
            raise ApiError(411, "A Content-Length header is required.")
        try:
            length = int(header)
        except ValueError as exc:
            raise ApiError(400, "Invalid Content-Length header.") from exc
        if length < 0:
            raise ApiError(400, "Invalid Content-Length header.")
        if length > MAX_BODY_BYTES:
            self.close_connection = True
            raise ApiError(413, f"Request body is too large (limit {MAX_BODY_BYTES // (1024 * 1024)} MB).")
        return length

    def _read_json(self, *, required: bool = True) -> Any:
        content_type = (self.headers.get("Content-Type") or "").split(";")[0].strip().lower()
        length = self._body_length(allow_missing=not required)
        if length > 0 and content_type and content_type not in ("application/json", "text/json"):
            self.close_connection = True
            raise ApiError(415, "Content-Type must be application/json.")
        raw = self.rfile.read(length) if length else b""
        if not raw.strip():
            if required:
                raise ApiError(400, "A JSON request body is required.")
            return {}
        try:
            return json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, ValueError) as exc:
            raise ApiError(400, "Request body must be valid UTF-8 JSON.") from exc

    # ---- dispatch ----------------------------------------------------------
    def do_GET(self) -> None:  # noqa: N802
        self._dispatch("GET")

    def do_HEAD(self) -> None:  # noqa: N802
        self._dispatch("GET")

    def do_POST(self) -> None:  # noqa: N802
        self._dispatch("POST")

    def do_PATCH(self) -> None:  # noqa: N802
        self._dispatch("PATCH")

    def do_PUT(self) -> None:  # noqa: N802
        self._dispatch("PUT")

    def do_DELETE(self) -> None:  # noqa: N802
        self._dispatch("DELETE")

    def _dispatch(self, method: str) -> None:
        try:
            parsed = urlparse(self.path)
            path = parsed.path or "/"
            if path.startswith("/api/") or path == "/api":
                self._handle_api(method, path.rstrip("/") or "/", parse_qs(parsed.query, keep_blank_values=True))
            elif method == "GET":
                self._serve_static(path)
            else:
                self._send_json(405, {"error": "Method not allowed."}, extra={"Allow": "GET"})
        except ApiError as exc:
            payload: dict[str, Any] = {"error": exc.message}
            if exc.details is not None:
                payload["details"] = exc.details
            try:
                self._send_json(exc.status, payload, extra=exc.headers or None)
            except Exception:
                pass
        except (IngestError, EvaluationError, SpreadsheetError) as exc:
            try:
                self._send_json(400, {"error": str(exc)})
            except Exception:
                pass
        except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
            self.close_connection = True
        except Exception:  # never leak a traceback to the browser
            if not getattr(self.server, "quiet", False):
                traceback.print_exc(file=sys.stderr)
            try:
                self._send_json(500, {"error": "An unexpected server error occurred. The details were written to the server log."})
            except Exception:
                self.close_connection = True

    # ---- static files ------------------------------------------------------
    def _serve_static(self, raw_path: str) -> None:
        web_dir: Path = self.server.web_dir
        rel = "index.html" if raw_path in ("", "/") else raw_path.lstrip("/")
        try:
            rel = unquote(rel)
        except Exception:
            self._static_not_found()
            return
        if "\\" in rel or "\x00" in rel:
            self._static_not_found()
            return
        parts = [p for p in rel.split("/") if p not in ("", ".")]
        if not parts or any(p == ".." or p.startswith(".") for p in parts):
            self._static_not_found()
            return
        try:
            base = web_dir.resolve()
            target = base.joinpath(*parts).resolve()
            target.relative_to(base)
        except (ValueError, OSError):
            self._static_not_found()
            return
        if not target.is_file():
            self._static_not_found()
            return
        ext = target.suffix.lower()
        if ext not in ALLOWED_STATIC_EXTENSIONS:
            self._static_not_found()
            return
        try:
            data = target.read_bytes()
        except OSError:
            self._static_not_found()
            return
        ctype = STATIC_TYPES.get(ext) or mimetypes.guess_type(target.name)[0] or "application/octet-stream"
        self._send(200, data, ctype, cache="no-cache")

    def _static_not_found(self) -> None:
        body = (
            "<!doctype html><html lang=\"en\"><meta charset=\"utf-8\"><title>Not found</title>"
            "<body style=\"font-family:system-ui;padding:2rem\"><h1>404 — Not found</h1>"
            "<p>This file does not exist. Return to the <a href=\"/\">app</a>.</p></body></html>"
        )
        self._send(404, body.encode("utf-8"), "text/html; charset=utf-8", cache="no-store")

    # ---- API routing -------------------------------------------------------
    def _handle_api(self, method: str, path: str, query: dict[str, list[str]]) -> None:
        conn = db.connect(self.server.db_path)
        try:
            self._route(method, path, query, conn)
        finally:
            try:
                conn.close()
            except Exception:
                pass

    def _method_not_allowed(self, allowed: str) -> None:
        raise ApiError(405, f"Method not allowed. Use {allowed} for this endpoint.", headers={"Allow": allowed})

    def _handle_custom_evaluation(self, conn) -> None:
        """Evaluate user-supplied labelled examples (Mode 6) and persist the run."""
        payload = self._read_json(required=True)
        if isinstance(payload, list):
            examples: Any = payload
            label_source = "custom"
            labeler = ""
            requested_llm = False
        elif isinstance(payload, dict):
            examples = payload.get("examples")
            if isinstance(examples, str):
                try:
                    examples = json.loads(examples)
                except ValueError as exc:
                    raise ApiError(400, "The examples field must be a JSON array of labelled examples.") from exc
            label_source = str(payload.get("label_source") or "custom").strip().lower() or "custom"
            if not re.fullmatch(r"[a-z0-9_-]{1,40}", label_source):
                raise ApiError(400, "label_source must be 1–40 characters using letters, digits, underscores or hyphens.")
            labeler = str(payload.get("labeler") or "").strip()[:120]
            requested_llm = bool(payload.get("use_llm", False))
        else:
            raise ApiError(400, "Provide a JSON array of examples or an object with an 'examples' array.")
        if not isinstance(examples, list) or not examples:
            raise ApiError(400, "Provide a non-empty JSON array of human-labelled examples.")
        if len(examples) > evaluation.MAX_EVAL_EXAMPLES:
            raise ApiError(400, f"At most {evaluation.MAX_EVAL_EXAMPLES} examples can be evaluated per run.")
        provider = provider_status()
        use_llm = requested_llm and bool(provider.get("configured"))
        result = evaluate_custom(
            conn,
            examples,
            use_llm=use_llm,
            persist=True,
            label_source=label_source,
            labeler=labeler or "Custom labeler (not specified)",
        )
        result["llm_requested"] = requested_llm
        result["llm_available"] = bool(provider.get("configured"))
        self._send_json(200, {
            "evaluation": result,
            "summary": summarize_evaluation(result),
            "message": f"Custom set evaluated: {result['metrics']['all_three_fields_exact']['correct']} of "
                       f"{result['metrics']['n_examples']} examples agree on all three fields.",
        })

    def _handle_ingest_spreadsheet(self, conn) -> None:
        """Ingest an uploaded .xlsx/.csv file: each data row becomes one evidence item."""
        payload = self._read_json(required=True)
        filename, data = decode_upload_payload(payload)
        defaults = payload.get("defaults")
        if defaults is None:
            defaults = {}
        if not isinstance(defaults, dict):
            raise ApiError(400, "defaults must be a JSON object.")
        result = ingest_spreadsheet(conn, filename, data, defaults)
        self._send_json(200, result)

    def _handle_custom_evaluation_spreadsheet(self, conn) -> None:
        """Evaluate labelled examples uploaded as an .xlsx/.csv file (Mode 6, isolated)."""
        payload = self._read_json(required=True)
        filename, data = decode_upload_payload(payload)
        label_source = str(payload.get("label_source") or "custom").strip().lower() or "custom"
        if not re.fullmatch(r"[a-z0-9_-]{1,40}", label_source):
            raise ApiError(400, "label_source must be 1–40 characters using letters, digits, underscores or hyphens.")
        labeler = str(payload.get("labeler") or "").strip()[:120]
        requested_llm = bool(payload.get("use_llm", False))
        provider = provider_status()
        use_llm = requested_llm and bool(provider.get("configured"))
        result = evaluate_custom_spreadsheet(
            conn,
            filename,
            data,
            use_llm=use_llm,
            persist=True,
            label_source=label_source,
            labeler=labeler or "Custom labeler (not specified)",
        )
        result["llm_requested"] = requested_llm
        result["llm_available"] = bool(provider.get("configured"))
        upload = result.get("upload") or {}
        n_valid = result["metrics"]["n_examples"]
        n_invalid = len(upload.get("row_errors") or [])
        message = (
            f"Spreadsheet evaluated: {result['metrics']['all_three_fields_exact']['correct']} of {n_valid} valid row(s) "
            "agree on all three fields."
        )
        if n_invalid:
            message += f" {n_invalid} row(s) were skipped; see the row errors for details."
        self._send_json(200, {
            "evaluation": result,
            "summary": summarize_evaluation(result),
            "upload": upload,
            "message": message,
        })

    def _handle_template(self, kind: str, query: dict[str, list[str]]) -> None:
        fmt = (_first(query, "format", "xlsx") or "xlsx").strip().lower()
        if fmt not in ("xlsx", "csv"):
            raise ApiError(400, "format must be 'xlsx' or 'csv'.")
        payload, content_type, filename = spreadsheet.template_bytes(kind, fmt)
        extra = {"Content-Disposition": f'attachment; filename="{filename}"'}
        if isinstance(payload, bytes):
            self._send(200, payload, content_type, extra=extra)
        else:
            self._send_text(200, payload, content_type, extra=extra)

    def _route(self, method: str, path: str, query: dict[str, list[str]], conn) -> None:
        # ---- health & metadata --------------------------------------------
        if path == "/api/health":
            if method != "GET":
                self._method_not_allowed("GET")
            self._send_json(200, {
                "status": "ok",
                "app": APP_NAME,
                "version": APP_VERSION,
                "time": utc_now(),
                "evidence": db.evidence_count(conn),
                "sources": db.source_count(conn),
                "provider": provider_status(),
            })
            return

        if path == "/api/meta":
            if method != "GET":
                self._method_not_allowed("GET")
            self._send_json(200, build_meta(conn))
            return

        if path == "/api/dashboard":
            if method != "GET":
                self._method_not_allowed("GET")
            self._send_json(200, build_dashboard(conn))
            return

        # ---- evidence ------------------------------------------------------
        if path == "/api/evidence":
            if method != "GET":
                self._method_not_allowed("GET")
            self._send_json(200, list_evidence_payload(conn, query))
            return

        reset_match = re.fullmatch(r"/api/evidence/([^/]+)/reset", path)
        if reset_match:
            if method != "POST":
                self._method_not_allowed("POST")
            evidence_id = unquote(reset_match.group(1))
            _get_evidence_or_404(conn, evidence_id)
            try:
                row = db.reset_evidence_to_auto(conn, evidence_id)
            except KeyError as exc:
                raise ApiError(404, f"Evidence item '{evidence_id}' was not found.") from exc
            except ValueError as exc:
                raise ApiError(400, str(exc)) from exc
            self._send_json(200, {
                "evidence": row,
                "source": db.get_source(conn, row["source_id"]),
                "message": f"Restored the automatic analysis for {evidence_id}.",
            })
            return

        evidence_match = re.fullmatch(r"/api/evidence/([^/]+)", path)
        if evidence_match:
            evidence_id = unquote(evidence_match.group(1))
            if method == "GET":
                row, source = _get_evidence_or_404(conn, evidence_id)
                self._send_json(200, {"evidence": row, "source": source})
                return
            if method == "PATCH":
                row, _ = _get_evidence_or_404(conn, evidence_id)
                payload = self._read_json(required=True)
                patch = _validate_evidence_patch(payload)
                try:
                    updated = db.update_evidence_human(conn, evidence_id, patch)
                except KeyError as exc:
                    raise ApiError(404, f"Evidence item '{evidence_id}' was not found.") from exc
                self._send_json(200, {
                    "evidence": updated,
                    "source": db.get_source(conn, updated["source_id"]),
                    "message": f"Saved human review for {evidence_id}.",
                })
                return
            self._method_not_allowed("GET, PATCH")

        # ---- sources -------------------------------------------------------
        if path == "/api/sources":
            if method != "GET":
                self._method_not_allowed("GET")
            sources = db.list_sources(conn)
            ev_ids: dict[str, list[str]] = {}
            for row in conn.execute("SELECT id, source_id FROM evidence ORDER BY id").fetchall():
                ev_ids.setdefault(row["source_id"], []).append(row["id"])
            for source in sources:
                source["evidence_ids"] = ev_ids.get(source["id"], [])
            self._send_json(200, {"count": len(sources), "sources": sources})
            return

        # ---- patterns / opportunities --------------------------------------
        if path == "/api/patterns":
            if method != "GET":
                self._method_not_allowed("GET")
            self._send_json(200, build_patterns(conn))
            return

        if path == "/api/opportunities":
            if method != "GET":
                self._method_not_allowed("GET")
            self._send_json(200, build_opportunities(conn))
            return

        # ---- golden set (read-only, author-confirmed evaluation artefact) --
        if path == "/api/golden-set":
            if method != "GET":
                self._method_not_allowed("GET")
            golden_path = ROOT / "data" / "golden_set_results.json"
            try:
                golden_payload = json.loads(golden_path.read_text(encoding="utf-8"))
            except FileNotFoundError as exc:
                raise ApiError(404, "The golden-set evaluation results have not been generated yet.") from exc
            except (OSError, ValueError) as exc:
                raise ApiError(500, "The golden-set evaluation results could not be read.") from exc
            self._send_json(200, golden_payload)
            return

        # ---- evaluation ----------------------------------------------------
        if path == "/api/evaluation":
            if method == "GET":
                self._send_json(200, {
                    "evaluation": latest_evaluation(conn),
                    "latest_bundled_benchmark": latest_benchmark_evaluation(conn),
                    "benchmark": _benchmark_info(),
                    "history": list_evaluation_runs(conn),
                    "provider": provider_status(),
                })
                return
            if method == "POST":
                self._handle_custom_evaluation(conn)
                return
            self._method_not_allowed("GET, POST")

        if path == "/api/evaluation/benchmark":
            if method != "POST":
                self._method_not_allowed("POST")
            payload = self._read_json(required=False)
            if payload is None:
                payload = {}
            if not isinstance(payload, dict):
                raise ApiError(400, "Request body must be a JSON object.")
            provider = provider_status()
            requested_llm = bool(payload.get("use_llm", False))
            use_llm = requested_llm and bool(provider.get("configured"))
            result = evaluate_benchmark(conn, use_llm=use_llm, persist=True)
            result["llm_requested"] = requested_llm
            result["llm_available"] = bool(provider.get("configured"))
            self._send_json(200, {
                "evaluation": result,
                "summary": summarize_evaluation(result),
                "message": f"Bundled benchmark evaluated: {result['metrics']['all_three_fields_exact']['correct']} of "
                           f"{result['metrics']['n_examples']} examples agree on all three fields.",
            })
            return

        if path == "/api/evaluation/custom":
            if method != "POST":
                self._method_not_allowed("POST")
            self._handle_custom_evaluation(conn)
            return

        if path == "/api/evaluation/custom/spreadsheet":
            if method != "POST":
                self._method_not_allowed("POST")
            self._handle_custom_evaluation_spreadsheet(conn)
            return

        if path == "/api/evaluation/template":
            if method != "GET":
                self._method_not_allowed("GET")
            self._handle_template("evaluation", query)
            return

        # ---- report / export -----------------------------------------------
        if path == "/api/report":
            if method != "GET":
                self._method_not_allowed("GET")
            rep = report.build_report(conn)
            extra = None
            if _as_query_bool(_first(query, "download")):
                extra = {"Content-Disposition": 'attachment; filename="shared-expense-research-report.json"'}
            self._send_json(200, rep, extra=extra)
            return

        if path == "/api/report.md":
            if method != "GET":
                self._method_not_allowed("GET")
            rep = report.build_report(conn)
            extra = {"Content-Disposition": 'inline; filename="shared-expense-research-report.md"'}
            if _as_query_bool(_first(query, "download")):
                extra = {"Content-Disposition": 'attachment; filename="shared-expense-research-report.md"'}
            self._send_text(200, rep["markdown"], "text/markdown; charset=utf-8", extra=extra)
            return

        if path == "/api/export":
            if method != "GET":
                self._method_not_allowed("GET")
            payload = build_export(conn)
            self._send_json(200, payload, extra={
                "Content-Disposition": 'attachment; filename="shared-expense-discovery-export.json"',
            })
            return

        # ---- ingestion -----------------------------------------------------
        if path == "/api/ingest/comment":
            if method != "POST":
                self._method_not_allowed("POST")
            payload = self._read_json(required=True)
            if not isinstance(payload, dict):
                raise ApiError(400, "Payload must be a JSON object.")
            result = ingest_evidence(conn, payload)
            self._send_json(201 if result["created"] else 200, result)
            return

        if path == "/api/ingest/batch":
            if method != "POST":
                self._method_not_allowed("POST")
            payload = self._read_json(required=True)
            if isinstance(payload, dict):
                unknown_keys = sorted(set(payload.keys()) - {"items"})
                if unknown_keys:
                    raise ApiError(400, f"Unknown batch field(s): {', '.join(unknown_keys)}. Use an 'items' array.")
                items = payload.get("items")
            elif isinstance(payload, list):
                items = payload
            else:
                raise ApiError(400, "Batch payload must be a JSON array or an object with an 'items' array.")
            if not isinstance(items, list):
                raise ApiError(400, "Batch payload must contain an 'items' array.")
            result = ingest_batch(conn, items)
            self._send_json(200, result)
            return

        if path == "/api/ingest/url":
            if method != "POST":
                self._method_not_allowed("POST")
            payload = self._read_json(required=True)
            if not isinstance(payload, dict):
                raise ApiError(400, "Payload must be a JSON object.")
            url = payload.get("url")
            if not isinstance(url, str) or not url.strip():
                raise ApiError(400, "A public page URL is required.")
            if len(url) > 2048:
                raise ApiError(400, "URL is too long (limit 2048 characters).")
            result = ingest_public_url(conn, url.strip(), allow_llm=bool(payload.get("allow_llm", True)))
            self._send_json(201 if result["created"] else 200, result)
            return

        if path == "/api/ingest/spreadsheet":
            if method != "POST":
                self._method_not_allowed("POST")
            self._handle_ingest_spreadsheet(conn)
            return

        if path == "/api/ingest/template":
            if method != "GET":
                self._method_not_allowed("GET")
            self._handle_template("ingest", query)
            return

        raise ApiError(404, f"Unknown API endpoint: {method} {path}")


# ---------------------------------------------------------------------------
# Server bootstrap
# ---------------------------------------------------------------------------

class EngineHTTPServer(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True

    def __init__(self, server_address: tuple[str, int], *, db_path: str | Path,
                 web_dir: str | Path = WEB_DIR, quiet: bool = False):
        self.db_path = str(db_path)
        self.web_dir = Path(web_dir)
        self.quiet = quiet
        super().__init__(server_address, EngineHandler)


def prepare_database(db_path: str | Path | None = None, *, reset: bool = False) -> tuple[Path, dict[str, Any]]:
    """Create the schema, optionally wipe the database, and load the seed corpus if empty."""
    path = Path(db_path) if db_path else db.DEFAULT_DB_PATH
    if reset and path.exists():
        path.unlink()
        for suffix in ("-wal", "-shm", "-journal"):
            extra = path.with_name(path.name + suffix)
            if extra.exists():
                extra.unlink()
    conn = db.connect(path)
    try:
        db.init_db(conn)
        stats = seed.ensure_seeded(conn)
    finally:
        conn.close()
    return path, stats


def make_server(host: str = "127.0.0.1", port: int = 8000, *, db_path: str | Path | None = None,
                web_dir: str | Path = WEB_DIR, reset: bool = False, quiet: bool = False) -> EngineHTTPServer:
    path, stats = prepare_database(db_path, reset=reset)
    server = EngineHTTPServer((host, int(port)), db_path=path, web_dir=web_dir, quiet=quiet)
    server.startup_stats = stats  # type: ignore[attr-defined]
    return server


def default_port(env: dict[str, str] | None = None) -> int:
    """Port from the PORT environment variable (hosting platforms) or 8000."""
    env = os.environ if env is None else env
    raw = (env.get("PORT", "") or "").strip()
    if raw:
        try:
            port = int(raw)
        except ValueError:
            port = 0
        if 0 < port < 65536:
            return port
    return 8000


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="app.py",
        description=f"{APP_NAME} — local web app (stdlib only).",
    )
    parser.add_argument("--host", default="127.0.0.1", help="Interface to bind (default: 127.0.0.1, local only).")
    parser.add_argument(
        "--port",
        type=int,
        default=default_port(),
        help="Port to listen on (default: 8000, or the PORT environment variable if set — used on hosting platforms).",
    )
    parser.add_argument("--db", default=None, help="Path to the SQLite database (default: data/engine.db).")
    parser.add_argument("--reset", action="store_true", help="Delete the database and reload the seed corpus before starting.")
    args = parser.parse_args(argv)

    try:
        httpd = make_server(args.host, args.port, db_path=args.db, reset=args.reset)
    except OSError as exc:
        print(f"Could not start the server on {args.host}:{args.port}: {exc}", file=sys.stderr)
        print("The port may already be in use. Try a different port, for example: py app.py --port 8010", file=sys.stderr)
        return 1
    except FileNotFoundError as exc:
        print(f"Startup failed: {exc}", file=sys.stderr)
        return 1

    stats = getattr(httpd, "startup_stats", {}) or {}
    shown_host = "127.0.0.1" if args.host in ("0.0.0.0", "::") else args.host
    url = f"http://{shown_host}:{args.port}/"
    print("")
    print(f"  {APP_NAME}  (v{APP_VERSION})")
    print(f"  {APP_TAGLINE}")
    print("")
    print(f"  App URL   : {url}")
    print(f"  Database  : {httpd.db_path}")
    print(f"  Evidence  : {stats.get('evidence_total', 0)} item(s) | Sources: {stats.get('sources_total', 0)}")
    if args.reset:
        print("  Database was reset and the seed corpus was reloaded.")
    print(f"  LLM layer : {provider_status()['mode']}")
    print("")
    print("  Press Ctrl+C to stop the server.")
    print("")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping server...")
    finally:
        httpd.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

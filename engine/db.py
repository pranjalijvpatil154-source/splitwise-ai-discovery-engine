"""SQLite persistence layer (stdlib sqlite3)."""

from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Any

from .utils import json_dumps, json_loads, sha256_hex, utc_now

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DB_PATH = ROOT / "data" / "engine.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS sources (
    id TEXT PRIMARY KEY,
    url TEXT NOT NULL,
    retrieval_url TEXT DEFAULT '',
    platform TEXT DEFAULT '',
    title TEXT DEFAULT '',
    published_date TEXT DEFAULT '',
    accessed_at TEXT DEFAULT '',
    source_type TEXT DEFAULT 'manual',
    public_source INTEGER DEFAULT 1,
    content_hash TEXT DEFAULT '',
    notes TEXT DEFAULT '',
    created_at TEXT DEFAULT ''
);
CREATE INDEX IF NOT EXISTS idx_sources_url ON sources(url);

CREATE TABLE IF NOT EXISTS evidence (
    id TEXT PRIMARY KEY,
    source_id TEXT NOT NULL REFERENCES sources(id) ON DELETE CASCADE,
    url TEXT DEFAULT '',
    discussion_id TEXT DEFAULT '',
    author_key TEXT DEFAULT '',
    independent_experience INTEGER DEFAULT 0,
    external_id TEXT DEFAULT '',
    excerpt TEXT NOT NULL,
    segment TEXT DEFAULT 'unknown',
    segments TEXT DEFAULT '[]',
    role TEXT DEFAULT 'unknown',
    roles TEXT DEFAULT '[]',
    actual_behaviour TEXT DEFAULT 'Not stated',
    behaviour_basis TEXT DEFAULT '',
    timing_category TEXT DEFAULT 'unclear',
    timing_label TEXT DEFAULT '',
    timing_days_min REAL,
    timing_days_max REAL,
    timing_evidence TEXT DEFAULT '',
    timing_basis TEXT DEFAULT '',
    timing_confidence TEXT DEFAULT '',
    unsettled INTEGER DEFAULT 0,
    vague_delay INTEGER DEFAULT 0,
    cycle_hint TEXT DEFAULT '',
    explicit_reason TEXT DEFAULT 'Not stated',
    workaround TEXT DEFAULT 'Not stated',
    problems TEXT DEFAULT '[]',
    themes TEXT DEFAULT '[]',
    theme_labels TEXT DEFAULT '[]',
    theme_evidence TEXT DEFAULT '{}',
    methods TEXT DEFAULT '[]',
    evidence_type TEXT DEFAULT 'unknown',
    evidence_type_label TEXT DEFAULT '',
    evidence_type_basis TEXT DEFAULT '',
    auto_json TEXT DEFAULT '{}',
    auto_timing_category TEXT DEFAULT '',
    auto_themes TEXT DEFAULT '[]',
    auto_evidence_type TEXT DEFAULT '',
    auto_role TEXT DEFAULT '',
    auto_segment TEXT DEFAULT '',
    engine_mode TEXT DEFAULT 'heuristic',
    confidence REAL DEFAULT 0,
    ai_summary TEXT DEFAULT '',
    human_validated INTEGER DEFAULT 0,
    human_notes TEXT DEFAULT '',
    dedupe_key TEXT UNIQUE,
    created_at TEXT DEFAULT '',
    updated_at TEXT DEFAULT ''
);
CREATE INDEX IF NOT EXISTS idx_evidence_source ON evidence(source_id);
CREATE INDEX IF NOT EXISTS idx_evidence_timing ON evidence(timing_category);
CREATE INDEX IF NOT EXISTS idx_evidence_discussion ON evidence(discussion_id);

CREATE TABLE IF NOT EXISTS evaluations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at TEXT DEFAULT '',
    engine_mode TEXT DEFAULT '',
    label_source TEXT DEFAULT '',
    payload TEXT DEFAULT '{}'
);

CREATE TABLE IF NOT EXISTS settings (
    key TEXT PRIMARY KEY,
    value TEXT DEFAULT ''
);
"""

EVIDENCE_JSON_FIELDS = ("segments", "roles", "problems", "themes", "theme_labels", "theme_evidence", "methods", "auto_json", "auto_themes")
EVIDENCE_BOOL_FIELDS = ("independent_experience", "unsettled", "vague_delay", "human_validated")


def connect(db_path: str | Path | None = None) -> sqlite3.Connection:
    path = Path(db_path) if db_path else DEFAULT_DB_PATH
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(path), timeout=20)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db(conn: sqlite3.Connection) -> None:
    conn.executescript(SCHEMA)
    conn.commit()


def row_to_evidence(row: sqlite3.Row | None) -> dict[str, Any] | None:
    if row is None:
        return None
    data = dict(row)
    for key in EVIDENCE_JSON_FIELDS:
        data[key] = json_loads(data.get(key), [] if key not in ("theme_evidence", "auto_json") else {})
    for key in EVIDENCE_BOOL_FIELDS:
        data[key] = bool(data.get(key))
    return data


def row_to_source(row: sqlite3.Row | None) -> dict[str, Any] | None:
    if row is None:
        return None
    data = dict(row)
    data["public_source"] = bool(data.get("public_source", 1))
    return data


def next_id(conn: sqlite3.Connection, table: str, prefix: str) -> str:
    rows = conn.execute(f"SELECT id FROM {table} WHERE id LIKE ?", (f"{prefix}%",)).fetchall()
    highest = 0
    for row in rows:
        suffix = row["id"][len(prefix):]
        if suffix.isdigit():
            highest = max(highest, int(suffix))
    return f"{prefix}{highest + 1:03d}"


def find_source_by_url(conn: sqlite3.Connection, url: str) -> dict[str, Any] | None:
    if not url:
        return None
    row = conn.execute("SELECT * FROM sources WHERE url = ? ORDER BY id LIMIT 1", (url,)).fetchone()
    return row_to_source(row)


def _refresh_source(conn: sqlite3.Connection, existing_id: str, source: dict[str, Any], url: str | None = None) -> dict[str, Any]:
    """Update metadata for an existing source without changing its stable ID."""
    conn.execute(
        """UPDATE sources SET url = COALESCE(NULLIF(?, ''), url),
           retrieval_url = COALESCE(NULLIF(?, ''), retrieval_url),
           platform = COALESCE(NULLIF(?, ''), platform), title = COALESCE(NULLIF(?, ''), title),
           published_date = COALESCE(NULLIF(?, ''), published_date),
           accessed_at = COALESCE(NULLIF(?, ''), accessed_at),
           source_type = COALESCE(NULLIF(?, ''), source_type),
           notes = CASE WHEN ? != '' THEN ? ELSE notes END
           WHERE id = ?""",
        (
            url or "", source.get("retrieval_url", ""), source.get("platform", ""), source.get("title", ""),
            source.get("published_date", ""), source.get("accessed_at", ""), source.get("source_type", ""),
            source.get("notes", ""), source.get("notes", ""), existing_id,
        ),
    )
    conn.commit()
    return get_source(conn, existing_id)  # type: ignore[return-value]


def upsert_source(conn: sqlite3.Connection, source: dict[str, Any], *, reuse_url: bool = True) -> dict[str, Any]:
    url = (source.get("url") or "").strip()
    if not url:
        raise ValueError("A public source URL is required for traceability.")
    existing_by_id = get_source(conn, source["id"]) if source.get("id") else None
    if existing_by_id:
        # Idempotent re-load of a source with an explicit ID (for example a seed reload).
        return _refresh_source(conn, existing_by_id["id"], source, url=url)
    if reuse_url:
        existing = find_source_by_url(conn, url)
        if existing and not source.get("id"):
            # Refresh metadata but keep the stable ID.
            return _refresh_source(conn, existing["id"], source)

    sid = source.get("id") or next_id(conn, "sources", "S")
    conn.execute(
        """INSERT INTO sources (id, url, retrieval_url, platform, title, published_date, accessed_at,
           source_type, public_source, content_hash, notes, created_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (
            sid, url, source.get("retrieval_url", ""), source.get("platform", "") or _platform_from_url(url),
            source.get("title", ""), source.get("published_date", ""), source.get("accessed_at", "") or utc_now(),
            source.get("source_type", "manual") or "manual", 1 if source.get("public_source", True) else 0,
            source.get("content_hash", ""), source.get("notes", ""), source.get("created_at", "") or utc_now(),
        ),
    )
    conn.commit()
    return get_source(conn, sid)  # type: ignore[return-value]


def _platform_from_url(url: str) -> str:
    try:
        from urllib.parse import urlparse
        host = urlparse(url).hostname or ""
        return host[4:] if host.startswith("www.") else host
    except Exception:
        return ""


def get_source(conn: sqlite3.Connection, source_id: str) -> dict[str, Any] | None:
    row = conn.execute("SELECT * FROM sources WHERE id = ?", (source_id,)).fetchone()
    return row_to_source(row)


def list_sources(conn: sqlite3.Connection) -> list[dict[str, Any]]:
    rows = conn.execute(
        """SELECT s.*, COUNT(e.id) AS evidence_count
           FROM sources s LEFT JOIN evidence e ON e.source_id = s.id
           GROUP BY s.id ORDER BY s.id"""
    ).fetchall()
    out = []
    for row in rows:
        data = row_to_source(row) or {}
        data["evidence_count"] = row["evidence_count"]
        out.append(data)
    return out


def evidence_dedupe_key(source_id: str, external_id: str, excerpt: str, discussion_id: str = "") -> str:
    raw = f"{source_id}|{external_id}|{discussion_id}|{excerpt.strip()}"
    return sha256_hex(raw)


def insert_evidence(conn: sqlite3.Connection, item: dict[str, Any], *, dedupe: bool = True) -> tuple[dict[str, Any], bool]:
    """Insert one evidence row. Returns (row, created)."""
    dedupe_key = item.get("dedupe_key") or evidence_dedupe_key(
        item["source_id"], item.get("external_id", ""), item["excerpt"], item.get("discussion_id", "")
    )
    if dedupe:
        existing = conn.execute("SELECT * FROM evidence WHERE dedupe_key = ?", (dedupe_key,)).fetchone()
        if existing:
            return row_to_evidence(existing), False  # type: ignore[return-value]

    eid = item.get("id") or next_id(conn, "evidence", "E")
    now = utc_now()
    auto = item.get("auto_json") or {}
    columns = {
        "id": eid,
        "source_id": item["source_id"],
        "url": item.get("url", ""),
        "discussion_id": item.get("discussion_id", ""),
        "author_key": item.get("author_key", ""),
        "independent_experience": 1 if item.get("independent_experience") else 0,
        "external_id": item.get("external_id", ""),
        "excerpt": item["excerpt"],
        "segment": item.get("segment", "unknown"),
        "segments": json_dumps(item.get("segments", [])),
        "role": item.get("role", "unknown"),
        "roles": json_dumps(item.get("roles", [])),
        "actual_behaviour": item.get("actual_behaviour", "Not stated"),
        "behaviour_basis": item.get("behaviour_basis", ""),
        "timing_category": item.get("timing_category", "unclear"),
        "timing_label": item.get("timing_label", ""),
        "timing_days_min": item.get("timing_days_min"),
        "timing_days_max": item.get("timing_days_max"),
        "timing_evidence": item.get("timing_evidence", ""),
        "timing_basis": item.get("timing_basis", ""),
        "timing_confidence": item.get("timing_confidence", ""),
        "unsettled": 1 if item.get("unsettled") else 0,
        "vague_delay": 1 if item.get("vague_delay") else 0,
        "cycle_hint": item.get("cycle_hint", ""),
        "explicit_reason": item.get("explicit_reason", "Not stated"),
        "workaround": item.get("workaround", "Not stated"),
        "problems": json_dumps(item.get("problems", [])),
        "themes": json_dumps(item.get("themes", [])),
        "theme_labels": json_dumps(item.get("theme_labels", [])),
        "theme_evidence": json_dumps(item.get("theme_evidence", {})),
        "methods": json_dumps(item.get("methods", [])),
        "evidence_type": item.get("evidence_type", "unknown"),
        "evidence_type_label": item.get("evidence_type_label", ""),
        "evidence_type_basis": item.get("evidence_type_basis", ""),
        "auto_json": json_dumps(auto),
        "auto_timing_category": auto.get("timing_category", ""),
        "auto_themes": json_dumps(auto.get("themes", [])),
        "auto_evidence_type": auto.get("evidence_type", ""),
        "auto_role": auto.get("role", ""),
        "auto_segment": auto.get("segment", ""),
        "engine_mode": item.get("engine_mode", "heuristic"),
        "confidence": float(item.get("confidence") or 0),
        "ai_summary": item.get("ai_summary", ""),
        "human_validated": 1 if item.get("human_validated") else 0,
        "human_notes": item.get("human_notes", ""),
        "dedupe_key": dedupe_key,
        "created_at": item.get("created_at", now),
        "updated_at": now,
    }
    cols = ", ".join(columns.keys())
    placeholders = ", ".join(["?"] * len(columns))
    conn.execute(f"INSERT INTO evidence ({cols}) VALUES ({placeholders})", tuple(columns.values()))
    conn.commit()
    return get_evidence(conn, eid), True  # type: ignore[return-value]


def get_evidence(conn: sqlite3.Connection, evidence_id: str) -> dict[str, Any] | None:
    row = conn.execute("SELECT * FROM evidence WHERE id = ?", (evidence_id,)).fetchone()
    return row_to_evidence(row)


def list_evidence(
    conn: sqlite3.Connection,
    *,
    timing: str = "",
    theme: str = "",
    segment: str = "",
    evidence_type: str = "",
    source_id: str = "",
    q: str = "",
    human_only: bool = False,
) -> list[dict[str, Any]]:
    rows = conn.execute("SELECT * FROM evidence ORDER BY id").fetchall()
    items = [row_to_evidence(r) for r in rows]
    out = []
    query = (q or "").strip().lower()
    for item in items:
        if timing and item["timing_category"] != timing:
            continue
        if theme and theme not in item["themes"]:
            continue
        if segment and segment not in (item["segments"] or [item["segment"]]):
            continue
        if evidence_type and item["evidence_type"] != evidence_type:
            continue
        if source_id and item["source_id"] != source_id:
            continue
        if human_only and not item["human_validated"]:
            continue
        if query:
            haystack = " ".join([
                item.get("excerpt", ""), item.get("ai_summary", ""), item.get("source_id", ""),
                item.get("timing_label", ""), " ".join(item.get("theme_labels", [])),
            ]).lower()
            if query not in haystack:
                continue
        out.append(item)
    return out


def update_evidence_human(conn: sqlite3.Connection, evidence_id: str, patch: dict[str, Any]) -> dict[str, Any]:
    """Apply a human validation edit to final labels (never edits the source excerpt)."""
    current = get_evidence(conn, evidence_id)
    if not current:
        raise KeyError(evidence_id)
    allowed = {"timing_category", "evidence_type", "role", "segment", "independent_experience", "human_notes", "themes", "human_validated"}
    updates: dict[str, Any] = {}
    if "timing_category" in patch and patch["timing_category"]:
        updates["timing_category"] = patch["timing_category"]
        updates["timing_basis"] = "human_validated"
    if "evidence_type" in patch and patch["evidence_type"]:
        updates["evidence_type"] = patch["evidence_type"]
        updates["evidence_type_basis"] = "human_validated"
    if "role" in patch and patch["role"]:
        updates["role"] = patch["role"]
    if "segment" in patch and patch["segment"]:
        updates["segment"] = patch["segment"]
        if patch["segment"] != "unknown":
            segs = list(current.get("segments") or [])
            if patch["segment"] not in segs:
                segs.insert(0, patch["segment"])
            updates["segments"] = json_dumps(segs)
    if "themes" in patch and isinstance(patch["themes"], list):
        from .config import THEMES
        clean_themes = [t for t in patch["themes"] if t in THEMES]
        updates["themes"] = json_dumps(clean_themes)
        updates["theme_labels"] = json_dumps([THEMES[t]["label"] for t in clean_themes])
    if "independent_experience" in patch:
        updates["independent_experience"] = 1 if patch["independent_experience"] else 0
    if "human_notes" in patch:
        updates["human_notes"] = str(patch["human_notes"] or "")[:1000]
    if updates:
        updates["human_validated"] = 1
        updates["updated_at"] = utc_now()
        # Keep the label consistent with timing_category when timing changes via human validation.
        if "timing_category" in updates:
            from .config import TIMING_CATEGORIES
            updates["timing_label"] = TIMING_CATEGORIES.get(updates["timing_category"], {}).get("label", "")
        if "evidence_type" in updates:
            from .config import EVIDENCE_TYPES
            updates["evidence_type_label"] = EVIDENCE_TYPES.get(updates["evidence_type"], "Unknown")
        cols = ", ".join(f"{k} = ?" for k in updates.keys())
        conn.execute(f"UPDATE evidence SET {cols} WHERE id = ?", (*updates.values(), evidence_id))
        conn.commit()
    return get_evidence(conn, evidence_id)  # type: ignore[return-value]


def reset_evidence_to_auto(conn: sqlite3.Connection, evidence_id: str) -> dict[str, Any]:
    """Discard human label edits and restore the preserved automatic analysis."""
    current = get_evidence(conn, evidence_id)
    if not current:
        raise KeyError(evidence_id)
    auto = current.get("auto_json") or {}
    if not auto:
        raise ValueError("No automatic analysis is stored for this evidence item.")
    from .config import EVIDENCE_TYPES, THEMES, TIMING_CATEGORIES
    timing = auto.get("timing_category", "unclear")
    etype = auto.get("evidence_type", "unknown")
    themes = [t for t in auto.get("themes", []) if t in THEMES]
    updates = {
        "timing_category": timing,
        "timing_label": TIMING_CATEGORIES.get(timing, {}).get("label", ""),
        "timing_days_min": auto.get("timing_days_min"),
        "timing_days_max": auto.get("timing_days_max"),
        "timing_evidence": auto.get("timing_evidence", ""),
        "timing_basis": auto.get("timing_basis", ""),
        "timing_confidence": auto.get("timing_confidence", ""),
        "unsettled": 1 if auto.get("unsettled") else 0,
        "vague_delay": 1 if auto.get("vague_delay") else 0,
        "cycle_hint": auto.get("cycle_hint", ""),
        "themes": json_dumps(themes),
        "theme_labels": json_dumps([THEMES[t]["label"] for t in themes]),
        "theme_evidence": json_dumps(auto.get("theme_evidence", {})),
        "problems": json_dumps(auto.get("problems", [])),
        "evidence_type": etype,
        "evidence_type_label": EVIDENCE_TYPES.get(etype, "Unknown"),
        "evidence_type_basis": auto.get("evidence_type_basis", ""),
        "role": auto.get("role", "unknown"),
        "roles": json_dumps(auto.get("roles", [])),
        "segment": auto.get("segment", "unknown"),
        "segments": json_dumps(auto.get("segments", [])),
        "explicit_reason": auto.get("explicit_reason", "Not stated"),
        "workaround": auto.get("workaround", "Not stated"),
        "actual_behaviour": auto.get("actual_behaviour", "Not stated"),
        "behaviour_basis": auto.get("behaviour_basis", ""),
        "confidence": float(auto.get("confidence") or 0),
        "ai_summary": auto.get("ai_summary", ""),
        "engine_mode": auto.get("engine_mode", "heuristic"),
        "human_validated": 0,
        "human_notes": "",
        "updated_at": utc_now(),
    }
    cols = ", ".join(f"{k} = ?" for k in updates.keys())
    conn.execute(f"UPDATE evidence SET {cols} WHERE id = ?", (*updates.values(), evidence_id))
    conn.commit()
    return get_evidence(conn, evidence_id)  # type: ignore[return-value]


def delete_evidence(conn: sqlite3.Connection, evidence_id: str) -> bool:
    cur = conn.execute("DELETE FROM evidence WHERE id = ?", (evidence_id,))
    conn.commit()
    return cur.rowcount > 0


def evidence_count(conn: sqlite3.Connection) -> int:
    return int(conn.execute("SELECT COUNT(*) AS n FROM evidence").fetchone()["n"])


def source_count(conn: sqlite3.Connection) -> int:
    return int(conn.execute("SELECT COUNT(*) AS n FROM sources").fetchone()["n"])


def save_evaluation(conn: sqlite3.Connection, payload: dict[str, Any], engine_mode: str, label_source: str) -> int:
    cur = conn.execute(
        "INSERT INTO evaluations (created_at, engine_mode, label_source, payload) VALUES (?, ?, ?, ?)",
        (utc_now(), engine_mode, label_source, json_dumps(payload)),
    )
    conn.commit()
    return int(cur.lastrowid)


def get_latest_evaluation(conn: sqlite3.Connection) -> dict[str, Any] | None:
    row = conn.execute("SELECT * FROM evaluations ORDER BY id DESC LIMIT 1").fetchone()
    if not row:
        return None
    data = dict(row)
    data["payload"] = json_loads(data.get("payload"), {})
    return data


def set_setting(conn: sqlite3.Connection, key: str, value: Any) -> None:
    conn.execute("INSERT INTO settings (key, value) VALUES (?, ?) ON CONFLICT(key) DO UPDATE SET value = excluded.value",
                 (key, json_dumps(value) if not isinstance(value, str) else value))
    conn.commit()


def get_setting(conn: sqlite3.Connection, key: str, default: Any = None) -> Any:
    row = conn.execute("SELECT value FROM settings WHERE key = ?", (key,)).fetchone()
    if not row:
        return default
    try:
        return json_loads(row["value"], row["value"])
    except Exception:
        return row["value"]

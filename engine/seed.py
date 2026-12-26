"""Seed corpus loading (idempotent) for the demo database."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

from . import db
from .ingestion import analyze_evidence, build_evidence_item
from .utils import utc_now

ROOT = Path(__file__).resolve().parents[1]
SEED_PATH = ROOT / "data" / "seed_corpus.json"


def read_seed_corpus(path: str | Path | None = None) -> dict[str, Any]:
    corpus_path = Path(path) if path else SEED_PATH
    if not corpus_path.exists():
        raise FileNotFoundError(
            f"Seed corpus not found at {corpus_path}. Run: py scripts/build_seed.py"
        )
    return json.loads(corpus_path.read_text(encoding="utf-8"))


def seed_metadata(path: str | Path | None = None) -> dict[str, Any]:
    corpus = read_seed_corpus(path)
    meta = dict(corpus.get("metadata") or {})
    meta["sources_defined"] = len(corpus.get("sources") or [])
    meta["evidence_defined"] = len(corpus.get("evidence") or [])
    meta.setdefault("title", "Seed public-feedback corpus")
    return meta


def load_seed(conn, path: str | Path | None = None) -> dict[str, Any]:
    """Load sources and evidence from data/seed_corpus.json. Safe to run repeatedly.

    Existing evidence rows (and any human validation edits) are never overwritten.
    """
    corpus = read_seed_corpus(path)
    source_map = {s["id"]: s for s in corpus.get("sources", [])}
    loaded_sources = 0
    for source in corpus.get("sources", []):
        before = db.get_source(conn, source["id"])
        db.upsert_source(conn, source, reuse_url=False)
        if not before:
            loaded_sources += 1

    created = skipped = 0
    for idx, ev in enumerate(corpus.get("evidence", []), 1):
        source = source_map.get(ev["source_id"]) or db.get_source(conn, ev["source_id"])
        if not source:
            continue
        context = {
            "source_type": ev.get("source_type") or source.get("source_type", ""),
            "platform": source.get("platform", ""),
            "evidence_type_hint": ev.get("evidence_type_hint"),
            "curation_note": ev.get("notes", "") or "",
        }
        # Seed replay is deterministic: the optional LLM is never used for it.
        analysis = analyze_evidence(ev["excerpt"], context, use_llm=False)
        analysis["_excerpt"] = ev["excerpt"]
        item = build_evidence_item(
            analysis,
            source_id=ev["source_id"],
            url=ev.get("url") or source.get("url", ""),
            external_id=str(ev.get("external_id") or ""),
            discussion_id=str(ev.get("discussion") or ev.get("discussion_id") or f"src-{ev['source_id']}"),
            author_key_value=str(ev.get("author_key") or ""),
            independent_experience=bool(ev.get("independent") or ev.get("independent_experience")),
        )
        eid = f"E{idx:03d}"
        if not db.get_evidence(conn, eid):
            item["id"] = eid
        row, was_created = db.insert_evidence(conn, item, dedupe=True)
        if was_created:
            created += 1
        else:
            skipped += 1

    return {
        "loaded_at": utc_now(),
        "sources_total": db.source_count(conn),
        "evidence_total": db.evidence_count(conn),
        "sources_created": loaded_sources,
        "evidence_created": created,
        "evidence_skipped": skipped,
    }


def ensure_seeded(conn) -> dict[str, Any]:
    """Load the seed corpus only when the evidence table is empty."""
    if db.evidence_count(conn) > 0:
        return {
            "seeded": False,
            "evidence_total": db.evidence_count(conn),
            "sources_total": db.source_count(conn),
        }
    stats = load_seed(conn)
    stats["seeded"] = True
    return stats


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Initialise and seed the Shared Expense AI Discovery Engine database.")
    parser.add_argument("--db", default=str(db.DEFAULT_DB_PATH), help="Path to the SQLite database.")
    parser.add_argument("--reset", action="store_true", help="Delete the existing database file before seeding.")
    args = parser.parse_args(argv)

    db_path = Path(args.db)
    if args.reset and db_path.exists():
        db_path.unlink()
        for suffix in ("-wal", "-shm"):
            extra = db_path.with_name(db_path.name + suffix)
            if extra.exists():
                extra.unlink()
    conn = db.connect(db_path)
    try:
        db.init_db(conn)
        stats = load_seed(conn)
    finally:
        conn.close()
    print(f"Database: {db_path}")
    print(f"Sources: {stats['sources_total']} | Evidence: {stats['evidence_total']} | Created now: {stats['evidence_created']} | Already present: {stats['evidence_skipped']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

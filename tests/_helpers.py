"""Shared helpers for the stdlib unittest suite."""

from __future__ import annotations

import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from engine import db, seed  # noqa: E402


def new_conn() -> sqlite3.Connection:
    """An empty in-memory database with the schema applied."""
    conn = sqlite3.connect(":memory:")
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    db.init_db(conn)
    return conn


def seeded_conn() -> sqlite3.Connection:
    """An in-memory database loaded with the bundled 66-item seed corpus."""
    conn = new_conn()
    seed.load_seed(conn)
    return conn

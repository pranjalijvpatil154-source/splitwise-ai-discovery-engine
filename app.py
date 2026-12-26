#!/usr/bin/env python3
"""Entry point for the Shared Expense AI Discovery Engine.

Usage:
    py app.py                 # start on http://127.0.0.1:8000 and seed the DB if empty
    py app.py --port 8010     # choose another port
    py app.py --reset         # wipe the local database and reload the seed corpus
    py app.py --help

Requires Python 3.10+ and no third-party packages.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from engine.server import main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main())

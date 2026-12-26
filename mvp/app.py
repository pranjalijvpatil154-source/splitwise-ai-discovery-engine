#!/usr/bin/env python3
"""Entry point for ClearBy, the AI-native MVP of the Splitwise study.

Usage:
    py mvp/app.py                     # start on http://127.0.0.1:8030
    py mvp/app.py --port 8040         # choose another port
    py mvp/app.py --host 0.0.0.0      # bind all interfaces (e.g. inside a container)
    py mvp/app.py --help

Environment variables (all optional) are documented in mvp/README.md. With no
LLM API key configured, ClearBy runs the clearly-labelled offline demo parser.
Requires Python 3.10+ and no third-party packages.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from mvp.server import main  # noqa: E402

if __name__ == "__main__":
    raise SystemExit(main())

"""Vercel Python serverless entrypoint wrapping TaxLedger FastAPI app."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "apps" / "api"))
for pkg in ("tax-rules", "tax-engine", "itr-schema", "document-parser", "validation", "analytics"):
    sys.path.insert(0, str(ROOT / "packages" / pkg))

from app.main import app  # noqa: E402,F401
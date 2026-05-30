"""Pytest configuration for relational-insight tests."""

from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
TOOLS_DIR = REPO_ROOT / "tools"

# Expose repository root and tools/ on sys.path so tests can import tool scripts
# without an installable package.
for p in (REPO_ROOT, TOOLS_DIR):
    sp = str(p)
    if sp not in sys.path:
        sys.path.insert(0, sp)

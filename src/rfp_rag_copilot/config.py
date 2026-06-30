from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[2]
load_dotenv(ROOT / ".env")

KB_DIR = ROOT / "data" / "knowledge_base"
OUTPUT_DIR = ROOT / "data" / "output"
MOCK_MODE = os.getenv("MOCK_MODE", "true").lower() == "true"

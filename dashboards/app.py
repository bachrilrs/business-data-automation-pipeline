from __future__ import annotations

import runpy
from pathlib import Path


VIEWER_PATH = Path(__file__).resolve().parents[1] / "app" / "viewer.py"

runpy.run_path(str(VIEWER_PATH), run_name="__main__")

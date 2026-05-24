from __future__ import annotations

from pathlib import Path


def run_validation(raw_dir: str | Path, exports_dir: str | Path) -> None:
    raw_dir = Path(raw_dir)
    exports_dir = Path(exports_dir)
    exports_dir.mkdir(parents=True, exist_ok=True)

    print(f"Validation step placeholder: {raw_dir} -> {exports_dir}")

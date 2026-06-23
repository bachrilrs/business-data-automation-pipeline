from __future__ import annotations

from pathlib import Path

import pandas as pd


EXPECTED_COLUMNS = {
    "customers.csv": ["customer_id", "email", "signup_date"],
    "orders.csv": [
        "order_id",
        "customer_id",
        "product_id",
        "order_date",
        "quantity",
        "channel",
        "currency",
        "status",
        "unit_price",
        "discount_pct",
        "revenue",
    ],
    "products.csv": ["product_id", "product_name", "category", "unit_cost", "selling_price"],
    "returns.csv": ["return_id", "order_id", "return_date", "refund_amount"],
    "stock.csv": ["product_id", "warehouse", "stock_qty", "reorder_threshold"],
    "marketing_campaigns.csv": ["campaign_id", "channel", "budget", "clicks", "conversions"],
}


def _validate_file(path: Path, expected_columns: list[str]) -> dict[str, object]:
    if not path.exists():
        return {
            "file": path.name,
            "status": "missing",
            "rows": 0,
            "columns": 0,
            "missing_columns": ", ".join(expected_columns),
            "duplicate_rows": 0,
            "empty_cells": 0,
        }

    df = pd.read_csv(path)
    missing_columns = [column for column in expected_columns if column not in df.columns]

    return {
        "file": path.name,
        "status": "ok" if not missing_columns else "columns_missing",
        "rows": len(df),
        "columns": len(df.columns),
        "missing_columns": ", ".join(missing_columns),
        "duplicate_rows": int(df.duplicated().sum()),
        "empty_cells": int(df.isna().sum().sum()),
    }


def run_validation(raw_dir: str | Path, exports_dir: str | Path) -> pd.DataFrame:
    raw_dir = Path(raw_dir)
    exports_dir = Path(exports_dir)
    exports_dir.mkdir(parents=True, exist_ok=True)

    summary = pd.DataFrame(
        [
            _validate_file(raw_dir / filename, expected_columns)
            for filename, expected_columns in EXPECTED_COLUMNS.items()
        ]
    )
    output_path = exports_dir / "validation_summary.csv"
    summary.to_csv(output_path, index=False)

    print(f"Validation summary exported to: {output_path}")
    return summary

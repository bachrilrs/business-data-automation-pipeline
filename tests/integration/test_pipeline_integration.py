from pathlib import Path

import pandas as pd

from business_pipeline.utils.cleaning import run_cleaning_pipeline


def test_cleaning_pipeline_creates_outputs(tmp_path):
    raw_dir = tmp_path / "raw"
    clean_dir = tmp_path / "clean"
    raw_dir.mkdir()

    pd.DataFrame(
        {
            "order_id": ["O1"],
            "customer_id": ["C1"],
            "product_id": ["P1"],
            "order_date": ["2026-01-01"],
            "quantity": [1],
            "unit_price": [100],
            "discount_pct": [0],
            "revenue": [100],
            "status": ["paid"],
            "currency": ["EUR"],
        }
    ).to_csv(raw_dir / "orders.csv", index=False)

    pd.DataFrame(
        {
            "customer_id": ["C1"],
            "email": ["client@example.com"],
            "signup_date": ["2026-01-01"],
        }
    ).to_csv(raw_dir / "customers.csv", index=False)

    pd.DataFrame(
        {
            "product_id": ["P1"],
            "unit_cost": [50],
            "selling_price": [100],
        }
    ).to_csv(raw_dir / "products.csv", index=False)

    run_cleaning_pipeline(raw_dir, clean_dir)

    assert (clean_dir / "clean_orders.csv").exists()
    assert (clean_dir / "clean_customers.csv").exists()
    assert (clean_dir / "clean_products.csv").exists()
    assert (clean_dir / "invalid" / "invalid_orders.csv").exists()

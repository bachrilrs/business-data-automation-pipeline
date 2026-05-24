import pandas as pd

from business_pipeline.utils.cleaning import (
    clean_customers,
    clean_orders,
    clean_products,
)


def test_clean_orders_valid_row():
    df = pd.DataFrame(
        {
            "order_id": ["O1"],
            "customer_id": ["C1"],
            "product_id": ["P1"],
            "order_date": ["2026-01-01"],
            "quantity": [2],
            "unit_price": [10.0],
            "discount_pct": [0],
            "revenue": [20.0],
            "status": ["Paid"],
            "currency": ["eur"],
        }
    )

    clean_df, invalid_df = clean_orders(df)

    assert len(clean_df) == 1
    assert len(invalid_df) == 0
    assert clean_df.iloc[0]["revenue"] == 20.0
    assert clean_df.iloc[0]["status"] == "paid"


def test_clean_orders_invalid_quantity():
    df = pd.DataFrame(
        {
            "order_id": ["O1"],
            "customer_id": ["C1"],
            "product_id": ["P1"],
            "order_date": ["2026-01-01"],
            "quantity": [0],
            "unit_price": [10.0],
            "discount_pct": [0],
            "revenue": [0],
            "status": ["paid"],
            "currency": ["EUR"],
        }
    )

    clean_df, invalid_df = clean_orders(df)

    assert len(clean_df) == 0
    assert len(invalid_df) == 1


def test_clean_customers_invalid_email():
    df = pd.DataFrame(
        {
            "customer_id": ["C1"],
            "email": ["bad-email"],
            "signup_date": ["2026-01-01"],
        }
    )

    clean_df, invalid_df = clean_customers(df)

    assert len(clean_df) == 0
    assert len(invalid_df) == 1


def test_clean_products_valid_row():
    df = pd.DataFrame(
        {
            "product_id": ["P1"],
            "unit_cost": [5.0],
            "selling_price": [10.0],
        }
    )

    clean_df, invalid_df = clean_products(df)

    assert len(clean_df) == 1
    assert len(invalid_df) == 0

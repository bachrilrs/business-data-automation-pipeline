from pathlib import Path
import pandas as pd

from .eda import (
    standardize_column_names,
    strip_string_columns,
    remove_duplicates,
    check_email_format,
)

# GENERIC CLEANING


def clean_base(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df = standardize_column_names(df)
    df = strip_string_columns(df)
    df = remove_duplicates(df)
    return df


def isolate_invalid_rows(
    df: pd.DataFrame,
    mask: pd.Series,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    valid_df = df[~mask].copy()
    invalid_df = df[mask].copy()
    return valid_df, invalid_df


def save_processed(df: pd.DataFrame, output_path: str | Path) -> None:
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False)


VALID_STATUS = ["paid", "shipped", "cancelled", "refunded", "pending"]
VALID_CURRENCIES = ["EUR", "USD", "GBP"]

STATUS_MAPPING = {
    "PAID??": "paid",
    "Paid": "paid",
    "SHIPPED": "shipped",
    "Refunded": "refunded",
    "Cancelled": "cancelled",
    "Pending": "pending",
}

# CLEANING FUNCTIONS FOR ORDERS DATASET


def clean_orders(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    df = clean_base(df)

    df["status"] = df["status"].replace(STATUS_MAPPING).str.lower()
    df["currency"] = df["currency"].str.upper()
    df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce")

    numeric_cols = ["quantity", "unit_price", "discount_pct", "revenue"]
    for col in numeric_cols:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    df["revenue"] = (
        df["unit_price"] * df["quantity"] * (1 - df["discount_pct"] / 100)
    ).round(2)

    invalid_mask = (
        df["order_id"].isna()
        | df["customer_id"].isna()
        | df["product_id"].isna()
        | df["order_date"].isna()
        | (df["quantity"] <= 0)
        | (df["unit_price"] <= 0)
        | (~df["status"].isin(VALID_STATUS))
        | (~df["currency"].isin(VALID_CURRENCIES))
    )

    return isolate_invalid_rows(df, invalid_mask)


# CLEANING FUNCTIONS FOR CUSTOMERS DATASET


def clean_customers(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    df = clean_base(df)

    df["signup_date"] = pd.to_datetime(df["signup_date"], errors="coerce")

    email_pattern = r"^[\w\.-]+@[\w\.-]+\.\w+$"
    invalid_mask = (
        df["customer_id"].isna()
        | df["email"].isna()
        | (~df["email"].astype(str).str.match(email_pattern))
        | df["signup_date"].isna()
    )

    return isolate_invalid_rows(df, invalid_mask)


# CLEANING FUNCTIONS FOR PRODUCTS DATASET


def clean_products(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    df = clean_base(df)

    for col in ["unit_cost", "selling_price"]:
        df[col] = pd.to_numeric(df[col], errors="coerce")

    invalid_mask = (
        df["product_id"].isna() | (df["unit_cost"] <= 0) | (df["selling_price"] <= 0)
    )

    return isolate_invalid_rows(df, invalid_mask)


def clean_returns(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    df = clean_base(df)

    df["return_date"] = pd.to_datetime(df["return_date"], errors="coerce")
    df["refund_amount"] = pd.to_numeric(df["refund_amount"], errors="coerce")

    invalid_mask = (
        df["return_id"].isna()
        | df["order_id"].isna()
        | df["return_date"].isna()
        | (df["refund_amount"] < 0)
    )

    return isolate_invalid_rows(df, invalid_mask)


def run_cleaning_pipeline(raw_dir: str | Path, processed_dir: str | Path) -> None:
    raw_dir = Path(raw_dir)
    processed_dir = Path(processed_dir)
    invalid_dir = processed_dir / "invalid"

    datasets = {
        "orders": clean_orders,
        "customers": clean_customers,
        "products": clean_products,
        "returns": clean_returns,
    }

    for name, cleaner in datasets.items():
        input_path = raw_dir / f"{name}.csv"
        if not input_path.exists() and name == "returns":
            continue

        df = pd.read_csv(input_path)
        clean_df, invalid_df = cleaner(df)

        save_processed(clean_df, processed_dir / f"clean_{name}.csv")
        save_processed(invalid_df, invalid_dir / f"invalid_{name}.csv")

        print(f"{name}: {len(clean_df)} clean rows | {len(invalid_df)} invalid rows")

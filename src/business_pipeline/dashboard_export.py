from __future__ import annotations

from pathlib import Path

import pandas as pd


ROOT_DIR = Path(__file__).resolve().parents[2]
DEFAULT_DASHBOARD_DATA_DIR = ROOT_DIR / "dashboards" / "data"

COLUMN_ALIASES = {
    "date": ["date", "order_date", "created_at", "invoice_date", "month"],
    "revenue": ["revenue", "sales", "amount", "total", "ca", "chiffre_affaires"],
    "order_id": ["order_id", "transaction_id", "invoice_id"],
    "customer_id": ["customer_id", "client_id", "user_id"],
    "channel": ["channel", "source", "acquisition_channel", "marketing_channel"],
    "category": ["category", "product_category", "segment", "family"],
    "product": ["product", "product_name", "item_name", "sku"],
    "quantity": ["quantity", "qty", "units"],
    "unit_price": ["unit_price", "price", "selling_price"],
    "conversion_rate": ["conversion_rate", "conversion", "conversion_pct"],
}


def _find_column(df: pd.DataFrame, logical_name: str) -> str | None:
    normalized = {column.lower().strip(): column for column in df.columns}

    for candidate in COLUMN_ALIASES[logical_name]:
        column = normalized.get(candidate)
        if column is not None:
            return column

    return None


def _series_or_na(df: pd.DataFrame, logical_name: str) -> pd.Series:
    column = _find_column(df, logical_name)
    if column is None:
        return pd.Series([pd.NA] * len(df), index=df.index)
    return df[column]


def build_dashboard_kpi_data(
    orders: pd.DataFrame,
    customers: pd.DataFrame,
    products: pd.DataFrame,
    marketing_campaigns: pd.DataFrame | None = None,
) -> pd.DataFrame:
    dataset = orders.copy()

    if "product_id" in dataset.columns and "product_id" in products.columns:
        dataset = dataset.merge(products, on="product_id", how="left")

    if "customer_id" in dataset.columns and "customer_id" in customers.columns:
        customer_columns = [
            column
            for column in ["customer_id", "acquisition_channel", "segment"]
            if column in customers.columns
        ]
        if len(customer_columns) > 1:
            dataset = dataset.merge(
                customers[customer_columns].drop_duplicates("customer_id"),
                on="customer_id",
                how="left",
                suffixes=("", "_customer"),
            )

    revenue = pd.to_numeric(_series_or_na(dataset, "revenue"), errors="coerce")
    if revenue.isna().all():
        quantity_col = _find_column(dataset, "quantity")
        unit_price_col = _find_column(dataset, "unit_price")
        if quantity_col and unit_price_col:
            quantity = pd.to_numeric(dataset[quantity_col], errors="coerce")
            unit_price = pd.to_numeric(dataset[unit_price_col], errors="coerce")
            revenue = quantity * unit_price

    order_id = _series_or_na(dataset, "order_id")
    customer_id = _series_or_na(dataset, "customer_id")

    conversion_rate = pd.to_numeric(
        _series_or_na(dataset, "conversion_rate"),
        errors="coerce",
    )
    if (
        conversion_rate.isna().all()
        and marketing_campaigns is not None
        and not marketing_campaigns.empty
    ):
        conversion_rate = _conversion_rate_by_customer_acquisition_channel(
            dataset,
            marketing_campaigns,
        )

    output = pd.DataFrame(
        {
            "date": pd.to_datetime(_series_or_na(dataset, "date"), errors="coerce"),
            "revenue": revenue,
            "orders": 1,
            "customers": 1,
            "conversion_rate": conversion_rate,
            "channel": _series_or_na(dataset, "channel"),
            "category": _series_or_na(dataset, "category"),
            "product": _series_or_na(dataset, "product"),
            "order_id": order_id,
            "customer_id": customer_id,
        }
    )

    output["date"] = output["date"].dt.date
    return output


def _conversion_rate_by_customer_acquisition_channel(
    dataset: pd.DataFrame,
    marketing_campaigns: pd.DataFrame,
) -> pd.Series:
    customer_channel_col = _find_column(dataset, "channel")
    if "acquisition_channel" in dataset.columns:
        customer_channel_col = "acquisition_channel"
    elif "acquisition_channel_customer" in dataset.columns:
        customer_channel_col = "acquisition_channel_customer"

    campaign_channel_col = _find_column(marketing_campaigns, "channel")
    if (
        customer_channel_col is None
        or campaign_channel_col is None
        or "clicks" not in marketing_campaigns.columns
        or "conversions" not in marketing_campaigns.columns
    ):
        return pd.Series([pd.NA] * len(dataset), index=dataset.index)

    campaigns = marketing_campaigns.copy()
    campaigns["clicks"] = pd.to_numeric(campaigns["clicks"], errors="coerce")
    campaigns["conversions"] = pd.to_numeric(campaigns["conversions"], errors="coerce")

    channel_rates = (
        campaigns.dropna(subset=[campaign_channel_col, "clicks", "conversions"])
        .groupby(campaign_channel_col, as_index=False)
        .agg(clicks=("clicks", "sum"), conversions=("conversions", "sum"))
    )
    channel_rates = channel_rates[channel_rates["clicks"] > 0]
    channel_rates["conversion_rate"] = (
        channel_rates["conversions"] / channel_rates["clicks"]
    )

    rate_by_channel = channel_rates.set_index(campaign_channel_col)["conversion_rate"]
    return dataset[customer_channel_col].map(rate_by_channel)


def export_dashboard_kpi_data(
    orders: pd.DataFrame,
    customers: pd.DataFrame,
    products: pd.DataFrame,
    marketing_campaigns: pd.DataFrame | None = None,
    output_dir: str | Path = DEFAULT_DASHBOARD_DATA_DIR,
) -> Path:
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    output_path = output_dir / "kpi_data.csv"
    build_dashboard_kpi_data(
        orders,
        customers,
        products,
        marketing_campaigns,
    ).to_csv(output_path, index=False)

    print(f"Dashboard KPI dataset exported to: {output_path}")
    return output_path

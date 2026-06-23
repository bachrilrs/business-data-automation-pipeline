#!/usr/bin/env python3
from pathlib import Path
import pandas as pd

from business_pipeline.dashboard_export import export_dashboard_kpi_data


ROOT_DIR = Path(__file__).resolve().parents[2]

DEFAULT_CLEAN_DIR = ROOT_DIR / "data" / "clean"
DEFAULT_EXPORT_DIR = ROOT_DIR / "data" / "exports"


def load_data(clean_dir: str | Path = DEFAULT_CLEAN_DIR):
    clean_dir = Path(clean_dir)
    orders = pd.read_csv(clean_dir / "clean_orders.csv")
    customers = pd.read_csv(clean_dir / "clean_customers.csv")
    products = pd.read_csv(clean_dir / "clean_products.csv")

    returns_path = clean_dir / "clean_returns.csv"
    returns = pd.read_csv(returns_path) if returns_path.exists() else pd.DataFrame()

    return orders, customers, products, returns


def compute_kpis(clean_dir: str | Path = DEFAULT_CLEAN_DIR):
    orders, customers, products, returns = load_data(clean_dir)

    orders["order_date"] = pd.to_datetime(orders["order_date"], errors="coerce")

    if "revenue" not in orders.columns:
        orders["revenue"] = orders["quantity"] * orders["unit_price"]

    total_revenue = orders["revenue"].sum()
    total_orders = orders["order_id"].nunique()
    average_order_value = total_revenue / total_orders if total_orders else 0

    return_rate = (
        returns["order_id"].nunique() / total_orders
        if not returns.empty and total_orders
        else 0
    )

    kpi_summary = pd.DataFrame(
        [
            {"kpi": "total_revenue", "value": round(total_revenue, 2)},
            {"kpi": "total_orders", "value": total_orders},
            {"kpi": "average_order_value", "value": round(average_order_value, 2)},
            {"kpi": "return_rate", "value": round(return_rate, 4)},
            {"kpi": "total_customers", "value": customers["customer_id"].nunique()},
            {"kpi": "total_products", "value": products["product_id"].nunique()},
        ]
    )

    monthly_revenue = (
        orders.assign(month=orders["order_date"].dt.to_period("M").astype(str))
        .groupby("month", as_index=False)["revenue"]
        .sum()
        .sort_values("month")
    )

    channel_performance = (
        orders.groupby("channel", as_index=False)
        .agg(
            revenue=("revenue", "sum"),
            orders=("order_id", "nunique"),
            avg_order_value=("revenue", "mean"),
        )
        .sort_values("revenue", ascending=False)
    )

    orders_products = orders.merge(products, on="product_id", how="left")

    top_products = (
        orders_products.groupby(["product_id", "product_name"], as_index=False)
        .agg(
            revenue=("revenue", "sum"),
            quantity_sold=("quantity", "sum"),
            orders=("order_id", "nunique"),
        )
        .sort_values("revenue", ascending=False)
        .head(10)
    )

    top_categories = (
        orders_products.groupby("category", as_index=False)
        .agg(
            revenue=("revenue", "sum"),
            quantity_sold=("quantity", "sum"),
        )
        .sort_values("revenue", ascending=False)
    )

    return {
        "kpi_summary": kpi_summary,
        "monthly_revenue": monthly_revenue,
        "channel_performance": channel_performance,
        "top_products": top_products,
        "top_categories": top_categories,
    }


def export_kpis(
    kpis: dict[str, pd.DataFrame],
    export_dir: str | Path = DEFAULT_EXPORT_DIR,
) -> None:
    export_dir = Path(export_dir)
    export_dir.mkdir(parents=True, exist_ok=True)

    for name, dataframe in kpis.items():
        output_path = export_dir / f"{name}.csv"
        dataframe.to_csv(output_path, index=False)


def export_dashboard_data(
    clean_dir: str | Path = DEFAULT_CLEAN_DIR,
    raw_dir: str | Path | None = None,
) -> Path:
    orders, customers, products, _returns = load_data(clean_dir)
    marketing_campaigns = pd.DataFrame()

    if raw_dir is not None:
        marketing_path = Path(raw_dir) / "marketing_campaigns.csv"
        if marketing_path.exists():
            marketing_campaigns = pd.read_csv(marketing_path)

    return export_dashboard_kpi_data(
        orders,
        customers,
        products,
        marketing_campaigns,
    )


def print_kpis(kpi_summary: pd.DataFrame):
    print("\n=== BUSINESS KPI SUMMARY ===\n")

    for _, row in kpi_summary.iterrows():
        print(f"{row['kpi']}: {row['value']}")

    print("\nKPI files exported to data/exports/\n")


def run_kpi(
    clean_dir: str | Path = DEFAULT_CLEAN_DIR,
    export_dir: str | Path = DEFAULT_EXPORT_DIR,
    raw_dir: str | Path | None = None,
) -> dict[str, pd.DataFrame]:
    kpis = compute_kpis(clean_dir)
    export_kpis(kpis, export_dir)
    export_dashboard_data(clean_dir, raw_dir)
    print_kpis(kpis["kpi_summary"])
    return kpis


if __name__ == "__main__":
    run_kpi()

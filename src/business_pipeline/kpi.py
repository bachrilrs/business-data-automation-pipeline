#!/usr/bin/env python3
from pathlib import Path
import pandas as pd


ROOT_DIR = Path(__file__).resolve().parents[2]

CLEAN_DIR = ROOT_DIR / "data" / "clean"
EXPORT_DIR = ROOT_DIR / "data" / "exports"
EXPORT_DIR.mkdir(parents=True, exist_ok=True)


def load_data():
    orders = pd.read_csv(CLEAN_DIR / "clean_orders.csv")
    customers = pd.read_csv(CLEAN_DIR / "clean_customers.csv")
    products = pd.read_csv(CLEAN_DIR / "clean_products.csv")

    returns_path = CLEAN_DIR / "clean_returns.csv"
    returns = pd.read_csv(returns_path) if returns_path.exists() else pd.DataFrame()

    return orders, customers, products, returns


def compute_kpis():
    orders, customers, products, returns = load_data()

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


def export_kpis(kpis: dict[str, pd.DataFrame]):
    for name, dataframe in kpis.items():
        output_path = EXPORT_DIR / f"{name}.csv"
        dataframe.to_csv(output_path, index=False)


def print_kpis(kpi_summary: pd.DataFrame):
    print("\n=== BUSINESS KPI SUMMARY ===\n")

    for _, row in kpi_summary.iterrows():
        print(f"{row['kpi']}: {row['value']}")

    print("\nKPI files exported to data/exports/\n")


def run_kpi():
    kpis = compute_kpis()
    export_kpis(kpis)
    print_kpis(kpis["kpi_summary"])


if __name__ == "__main__":
    run_kpi()
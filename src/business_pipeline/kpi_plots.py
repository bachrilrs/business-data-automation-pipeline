#!/usr/bin/env python3
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from business_pipeline.utils.utils_kpi_plots import *


ROOT_DIR = Path(__file__).resolve().parents[2]

EXPORT_DIR = ROOT_DIR / "data" / "exports"
FIGURE_DIR = ROOT_DIR / "dashboards" / "figures"


color_palette_kpi = {
    "total_revenue": "#1f77b4",
    "total_orders": "#ff7f0e",
    "average_order_value": "#2ca02c",
    "return_rate": "#d62728",
    "total_customers": "#9467bd",
    "total_products": "#8c564b",
}

color_palette_categories = {
    "Sports": "#1f77b4",
    "Home": "#ff7f0e",
    "Electronics": "#2ca02c",
    "Beauty": "#d62728",
    "Office": "#9467bd",
    "Food": "#8c564b",
    "Fashion": "#e377c2",
}


def plot_monthly_revenue(
    input_dir: str | Path = EXPORT_DIR, output_dir: str | Path = FIGURE_DIR
) -> None:
    output_dir = ensure_output_dir(output_dir)

    df = load_csv(Path(input_dir) / "monthly_revenue.csv")
    require_columns(df, ["month", "revenue"], "monthly_revenue.csv")

    plt.figure(figsize=(10, 5))
    plt.plot(
        df["month"], df["revenue"], marker="o", color=color_palette_kpi["total_revenue"]
    )
    plt.title("Chiffre d'affaires mensuel")
    plt.xlabel("Mois")
    plt.ylabel("Chiffre d'affaires (€)")
    plt.xticks(rotation=45)

    save_plot(output_dir / "monthly_revenue.png")


def plot_channel_performance(
    input_dir: str | Path = EXPORT_DIR, output_dir: str | Path = FIGURE_DIR
) -> None:
    output_dir = ensure_output_dir(output_dir)

    df = load_csv(Path(input_dir) / "channel_performance.csv")
    require_columns(df, ["channel", "revenue"], "channel_performance.csv")

    df = df.sort_values("revenue", ascending=False)

    plt.figure(figsize=(8, 5))
    plt.bar(
        df["channel"],
        df["revenue"],
        color=[color_palette_categories.get(c, "#4f37b9") for c in df["channel"]],
    )
    plt.title("Chiffre d'affaires par canal")
    plt.xlabel("Canal")
    plt.ylabel("Chiffre d'affaires (€)")
    plt.xticks(rotation=30)

    save_plot(output_dir / "channel_performance.png")


def plot_top_products(input_dir: str | Path = EXPORT_DIR, output_dir: str | Path = FIGURE_DIR) -> None:

    output_dir = ensure_output_dir(output_dir)

    df = load_csv(Path(input_dir) / "top_products.csv")
    require_columns(df, ["product_name", "revenue"], "top_products.csv")

    df = df.sort_values("revenue", ascending=True).tail(10)

    plt.figure(figsize=(10, 6))
    plt.barh(
        df["product_name"],
        df["revenue"],
        color=[color_palette_categories.get(c, "#4f37b9") for c in df["product_name"]],
    )
    plt.title("Top produits par chiffre d'affaires")
    plt.xlabel("Chiffre d'affaires (€)")
    plt.ylabel("Produit")

    save_plot(output_dir / "top_products.png")


def plot_top_categories(
    input_dir: str | Path = EXPORT_DIR, output_dir: str | Path = FIGURE_DIR
) -> None:
    output_dir = ensure_output_dir(output_dir)

    df = load_csv(Path(input_dir) / "top_categories.csv")
    require_columns(df, ["category", "revenue"], "top_categories.csv")

    df = df.sort_values("revenue", ascending=False)

    plt.figure(figsize=(9, 5))
    plt.bar(
        df["category"],
        df["revenue"],
        color=[color_palette_categories.get(c, "#4f37b9") for c in df["category"]],
    )
    plt.title("Chiffre d'affaires par catégorie")
    plt.xlabel("Catégorie")
    plt.ylabel("Chiffre d'affaires (€)")
    plt.xticks(rotation=30)

    save_plot(output_dir / "top_categories.png")


def run_kpi_plots(
    input_dir: str | Path = EXPORT_DIR, output_dir: str | Path = FIGURE_DIR
) -> None:
    plot_monthly_revenue(input_dir, output_dir)
    plot_channel_performance(input_dir, output_dir)
    plot_top_products(input_dir, output_dir)
    plot_top_categories(input_dir, output_dir)

    print(f"KPI plots exported to: {output_dir}")


if __name__ == "__main__":
    run_kpi_plots()

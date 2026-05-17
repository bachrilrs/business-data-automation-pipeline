#!/usr/bin/env python3éé
from pathlib import Path
import pandas as pd


ROOT_DIR = Path(__file__).resolve().parents[2]
CLEAN_DIR = ROOT_DIR / "data" / "clean"
EXPORT_DIR = ROOT_DIR / "data" / "exports"


def load_if_exists(path: Path) -> pd.DataFrame:
    if path.exists():
        return pd.read_csv(path)
    return pd.DataFrame()


def run_exports() -> None:
    EXPORT_DIR.mkdir(parents=True, exist_ok=True)

    files = {
        "KPI Summary": EXPORT_DIR / "kpi_summary.csv",
        "Monthly Revenue": EXPORT_DIR / "monthly_revenue.csv",
        "Channel Performance": EXPORT_DIR / "channel_performance.csv",
        "Top Products": EXPORT_DIR / "top_products.csv",
        "Top Categories": EXPORT_DIR / "top_categories.csv",
        "Clean Orders": CLEAN_DIR / "clean_orders.csv",
        "Clean Customers": CLEAN_DIR / "clean_customers.csv",
        "Clean Products": CLEAN_DIR / "clean_products.csv",
    }

    output_path = EXPORT_DIR / "client_report.xlsx"

    with pd.ExcelWriter(output_path, engine="openpyxl") as writer:
        for sheet_name, path in files.items():
            df = load_if_exists(path)

            if not df.empty:
                df.to_excel(writer, sheet_name=sheet_name[:31], index=False)

    print(f"Client report exported to: {output_path}")


if __name__ == "__main__":
    run_exports()
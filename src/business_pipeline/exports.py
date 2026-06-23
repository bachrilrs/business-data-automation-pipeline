#!/usr/bin/env python3
from pathlib import Path
import pandas as pd


ROOT_DIR = Path(__file__).resolve().parents[2]
DEFAULT_CLEAN_DIR = ROOT_DIR / "data" / "clean"
DEFAULT_EXPORT_DIR = ROOT_DIR / "data" / "exports"


def load_if_exists(path: Path) -> pd.DataFrame:
    if path.exists():
        return pd.read_csv(path)
    return pd.DataFrame()


def run_exports(
    clean_dir: str | Path = DEFAULT_CLEAN_DIR,
    export_dir: str | Path = DEFAULT_EXPORT_DIR,
) -> Path:
    clean_dir = Path(clean_dir)
    export_dir = Path(export_dir)
    export_dir.mkdir(parents=True, exist_ok=True)

    files = {
        "KPI Summary": export_dir / "kpi_summary.csv",
        "Monthly Revenue": export_dir / "monthly_revenue.csv",
        "Channel Performance": export_dir / "channel_performance.csv",
        "Top Products": export_dir / "top_products.csv",
        "Top Categories": export_dir / "top_categories.csv",
        "Validation": export_dir / "validation_summary.csv",
        "Clean Orders": clean_dir / "clean_orders.csv",
        "Clean Customers": clean_dir / "clean_customers.csv",
        "Clean Products": clean_dir / "clean_products.csv",
    }

    output_path = export_dir / "client_report.xlsx"

    with pd.ExcelWriter(output_path, engine="openpyxl") as writer:
        for sheet_name, path in files.items():
            df = load_if_exists(path)

            if not df.empty:
                df.to_excel(writer, sheet_name=sheet_name[:31], index=False)

    print(f"Client report exported to: {output_path}")
    return output_path


if __name__ == "__main__":
    run_exports()

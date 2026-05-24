from pathlib import Path
import pandas as pd
import re


# =========================
# BASIC DATASET INFO
# =========================


def dataset_shape(df: pd.DataFrame) -> tuple:
    return df.shape


def dataset_columns(df: pd.DataFrame) -> list:
    return df.columns.tolist()


def dataset_dtypes(df: pd.DataFrame) -> pd.Series:
    return df.dtypes


# =========================
# MISSING VALUES
# =========================


def check_missing_values(df: pd.DataFrame) -> pd.Series:
    return df.isna().sum()


def missing_value_percentage(df: pd.DataFrame) -> pd.Series:
    return (df.isna().mean() * 100).round(2)


# =========================
# DUPLICATES
# =========================


def check_duplicates(df: pd.DataFrame) -> int:
    return df.duplicated().sum()


def check_duplicates_in_column(df: pd.DataFrame, column: str) -> int:
    return df.duplicated(subset=[column]).sum()


# =========================
# PRIMARY KEY
# =========================


def primary_key_check(df: pd.DataFrame, column: str) -> bool:
    return df[column].notna().all() and df[column].is_unique


# =========================
# NUMERIC CHECKS
# =========================


def check_negative_values(df: pd.DataFrame, column: str) -> int:
    values = pd.to_numeric(df[column], errors="coerce")
    return (values < 0).sum()


def check_zero_values(df: pd.DataFrame, column: str) -> int:
    values = pd.to_numeric(df[column], errors="coerce")
    return (values == 0).sum()


def check_non_positive_values(df: pd.DataFrame, column: str) -> int:
    values = pd.to_numeric(df[column], errors="coerce")
    return (values <= 0).sum()


def check_outliers_iqr(df: pd.DataFrame, column: str) -> pd.DataFrame:

    values = pd.to_numeric(df[column], errors="coerce")
    q1 = values.quantile(0.25)
    q3 = values.quantile(0.75)
    iqr = q3 - q1
    lower = q1 - 1.5 * iqr
    upper = q3 + 1.5 * iqr

    return df[(values < lower) | (values > upper)]


# =========================
# DATETIME VALIDATION
# =========================


def check_datetime_format(df: pd.DataFrame, column: str) -> int:
    parsed = pd.to_datetime(df[column], errors="coerce")
    return parsed.isna().sum()


def check_future_dates(df: pd.DataFrame, column: str) -> int:

    dates = pd.to_datetime(df[column], errors="coerce")

    return int((dates > pd.Timestamp.today()).sum())


# =========================
# EMAIL PHONE NUMBER VALIDATION
# =========================


def check_email_format(df: pd.DataFrame, column: str = "email") -> int:
    pattern = r"^[\w\.-]+@[\w\.-]+\.\w+$"
    return (~df[column].astype(str).str.match(pattern)).sum()


def check_phone_format(df: pd.DataFrame, column: str = "phone") -> int:
    pattern = r"^\+?(\d{1,3})?[-.\s]?\(?\d{1,4}?\)?[-.\s]?\d{1,4}[-.\s]?\d{1,9}$"
    return (~df[column].astype(str).str.match(pattern)).sum()


# =========================
# CATEGORY / ENUM CHECKS
# =========================


def check_allowed_values(
    df: pd.DataFrame,
    column: str,
    allowed_values: list[str],
) -> int:
    return (~df[column].isin(allowed_values)).sum()


# =========================
# FOREIGN KEY CHECKS
# =========================


def check_foreign_key(
    child_df: pd.DataFrame,
    child_column: str,
    parent_df: pd.DataFrame,
    parent_column: str,
) -> int:
    return (~child_df[child_column].isin(parent_df[parent_column])).sum()


# =========================
# DATA CLEANING HELPERS
# =========================


def check_required_columns(df: pd.DataFrame, required_columns: list[str]) -> list[str]:
    return [col for col in required_columns if col not in df.columns]


def remove_duplicates(df: pd.DataFrame) -> pd.DataFrame:
    return df.drop_duplicates()


def standardize_column_names(df: pd.DataFrame) -> pd.DataFrame:
    df.columns = df.columns.str.strip().str.lower().str.replace(" ", "_")
    return df


def strip_string_columns(df: pd.DataFrame) -> pd.DataFrame:

    df = df.copy()
    object_cols = df.select_dtypes(include="object").columns
    for col in object_cols:
        df[col] = df[col].where(df[col].isna(), df[col].astype(str).str.strip())

    return df


def convert_to_datetime(df: pd.DataFrame, column: str) -> pd.DataFrame:
    df[column] = pd.to_datetime(df[column], errors="coerce")
    return df


def fill_missing_values(
    df: pd.DataFrame,
    column: str,
    value,
) -> pd.DataFrame:
    df[column] = df[column].fillna(value)
    return df


# =========================
# KPI HELPERS
# =========================


def total_revenue(df: pd.DataFrame, revenue_column: str = "revenue") -> float:
    return round(df[revenue_column].sum(), 2)


def average_order_value(df: pd.DataFrame, revenue_column: str = "revenue") -> float:
    return round(df[revenue_column].mean(), 2)


def revenue_by_group(
    df: pd.DataFrame,
    group_column: str,
    revenue_column: str = "revenue",
) -> pd.DataFrame:
    return (
        df.groupby(group_column)[revenue_column]
        .sum()
        .reset_index()
        .sort_values(revenue_column, ascending=False)
    )


def check_revenue_consistency(df: pd.DataFrame) -> int:

    expected = df["unit_price"] * df["quantity"] * (1 - df["discount_pct"] / 100)
    diff = (df["revenue"] - expected).abs()
    return int((diff > 0.01).sum())


# =========================
# MARKDOWN REPORT
# =========================


def mini_report_to_md(
    name: str,
    df: pd.DataFrame,
    output_path: str | Path,
    primary_key: str | None = None,
) -> None:

    output_path = Path(output_path)

    lines = []

    lines.append(f"# EDA Report — {name}\n")

    lines.append("## Shape\n")
    lines.append(f"- Rows: {df.shape[0]}")
    lines.append(f"- Columns: {df.shape[1]}\n")

    lines.append("## Columns\n")
    lines.append("\n".join([f"- {c}" for c in df.columns]))
    lines.append("\n")

    lines.append("## Data Types\n")
    dtypes_df = df.dtypes.astype(str).reset_index()
    dtypes_df.columns = ["column", "dtype"]
    lines.append(
        dtypes_df.to_markdown(index=False, tablefmt="github", disable_numparse=True)
    )
    lines.append("\n")

    lines.append("## Missing Values\n")
    missing_df = df.isna().sum().reset_index()
    missing_df.columns = ["column", "missing_count"]
    lines.append(
        missing_df.to_markdown(index=False, tablefmt="github", disable_numparse=True)
    )
    lines.append("\n")

    lines.append("## Missing Percentage\n")
    missing_pct_df = (df.isna().mean() * 100).round(2).reset_index()
    missing_pct_df.columns = ["column", "missing_pct"]
    lines.append(
        missing_pct_df.to_markdown(
            index=False, tablefmt="github", disable_numparse=True
        )
    )
    lines.append("\n")

    lines.append("## Duplicate Rows\n")
    lines.append(f"- {df.duplicated().sum()}\n")

    if primary_key and primary_key in df.columns:
        lines.append("## Primary Key Check\n")
        lines.append(f"- Unique: {df[primary_key].is_unique}")
        lines.append(f"- Duplicate values: {df.duplicated(subset=[primary_key]).sum()}")
        lines.append("\n")

    numeric_cols = df.select_dtypes(include="number").columns

    if len(numeric_cols) > 0:
        lines.append("## Numeric Summary\n")
        lines.append(
            df[numeric_cols]
            .describe()
            .to_markdown(tablefmt="github", disable_numparse=True)
        )
        lines.append("\n")

    output_path.write_text("\n".join(lines), encoding="utf-8")

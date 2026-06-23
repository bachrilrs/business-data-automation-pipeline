#!/usr/bin/env python3

"""Tableau de bord Streamlit pour les KPI business et les figures du pipeline."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import streamlit as st
from PIL import Image


ROOT_DIR = Path(__file__).resolve().parents[1]
FIG_DIR = ROOT_DIR / "dashboards" / "figures"
KPI_DATA_PATH = ROOT_DIR / "dashboards" / "data" / "kpi_data.csv"

FIGURE_TITLES = {
    "channel_performance": "Chiffre d'affaires par canal",
    "monthly_revenue": "Chiffre d'affaires mensuel",
    "top_categories": "Top catégories par chiffre d'affaires",
    "top_products": "Top produits par chiffre d'affaires",
}


def load_figures() -> list[Path]:
    """Charge les figures générées par le pipeline."""
    if not FIG_DIR.exists():
        return []

    return sorted(
        path
        for path in FIG_DIR.iterdir()
        if path.suffix.lower() in {".png", ".jpg", ".jpeg"}
    )


def load_kpi_data() -> pd.DataFrame | None:
    """Charge le fichier KPI structuré utilisé par le tableau de bord."""
    if not KPI_DATA_PATH.exists():
        return None

    try:
        df = pd.read_csv(KPI_DATA_PATH)
    except (OSError, pd.errors.EmptyDataError, pd.errors.ParserError) as exc:
        st.warning(f"Fichier KPI invalide : {exc}")
        return None

    if df.empty:
        st.warning("Le fichier KPI est vide.")
        return None

    return df


def _numeric_sum(df: pd.DataFrame, column: str) -> float | None:
    if column not in df.columns:
        return None

    values = pd.to_numeric(df[column], errors="coerce")
    if values.notna().sum() == 0:
        return None

    return float(values.sum())


def _unique_count(df: pd.DataFrame, column: str) -> int | None:
    if column not in df.columns:
        return None

    values = df[column].dropna()
    if values.empty:
        return None

    return int(values.nunique())


def _format_currency(value: float | None) -> str:
    if value is None:
        return "N/A"
    return f"{value:,.2f} EUR".replace(",", " ")


def _format_integer(value: float | int | None) -> str:
    if value is None:
        return "N/A"
    return f"{int(value):,}".replace(",", " ")


def _format_percentage(value: float | None) -> str:
    if value is None:
        return "Non disponible"

    percentage = value * 100 if value <= 1 else value
    return f"{percentage:.2f}%"


def calculate_business_kpis(df: pd.DataFrame) -> dict[str, str]:
    """Calcule les KPI business à partir des colonnes disponibles."""
    total_revenue = _numeric_sum(df, "revenue")

    total_orders = _unique_count(df, "order_id")
    if total_orders is None:
        total_orders_sum = _numeric_sum(df, "orders")
        total_orders = int(total_orders_sum) if total_orders_sum is not None else None

    total_customers = _unique_count(df, "customer_id")
    if total_customers is None:
        total_customers_sum = _numeric_sum(df, "customers")
        total_customers = (
            int(total_customers_sum) if total_customers_sum is not None else None
        )

    average_order_value = (
        total_revenue / total_orders
        if total_revenue is not None and total_orders not in {None, 0}
        else None
    )

    conversion_rate = None
    if "conversion_rate" in df.columns:
        values = pd.to_numeric(df["conversion_rate"], errors="coerce").dropna()
        if not values.empty:
            conversion_rate = float(values.mean())

    best_channel = "Non disponible"
    if {"channel", "revenue"}.issubset(df.columns):
        channel_revenue = (
            df.assign(revenue=pd.to_numeric(df["revenue"], errors="coerce"))
            .dropna(subset=["channel", "revenue"])
            .groupby("channel")["revenue"]
            .sum()
            .sort_values(ascending=False)
        )
        if not channel_revenue.empty:
            best_channel = str(channel_revenue.index[0])

    return {
        "total_revenue": _format_currency(total_revenue),
        "total_orders": _format_integer(total_orders),
        "total_customers": _format_integer(total_customers),
        "average_order_value": _format_currency(average_order_value),
        "conversion_rate": _format_percentage(conversion_rate),
        "best_channel": best_channel,
    }


def render_business_kpis(df: pd.DataFrame | None) -> None:
    """Affiche les KPI business sans remplacer les valeurs absentes par zéro."""
    if df is None:
        kpis = {
            "total_revenue": "Non disponible",
            "total_orders": "Non disponible",
            "total_customers": "Non disponible",
            "average_order_value": "Non disponible",
            "conversion_rate": "Non disponible",
            "best_channel": "Non disponible",
        }
    else:
        kpis = calculate_business_kpis(df)

    first_row = st.columns(3)
    second_row = st.columns(3)

    with first_row[0]:
        st.metric("Chiffre d'affaires total", kpis["total_revenue"])
    with first_row[1]:
        st.metric("Commandes totales", kpis["total_orders"])
    with first_row[2]:
        st.metric("Clients uniques", kpis["total_customers"])
    with second_row[0]:
        st.metric("Panier moyen", kpis["average_order_value"])
    with second_row[1]:
        st.metric("Taux de conversion", kpis["conversion_rate"])
    with second_row[2]:
        st.metric("Meilleur canal", kpis["best_channel"])


def render_sidebar_debug(df: pd.DataFrame | None) -> None:
    """Affiche un bloc technique discret dans la barre latérale."""
    st.sidebar.title("Statut du dashboard")
    st.sidebar.write(f"CSV chargé : {'oui' if df is not None else 'non'}")
    st.sidebar.write(f"Lignes : {len(df) if df is not None else 0}")
    st.sidebar.write(f"Colonnes : {len(df.columns) if df is not None else 0}")


def render_header() -> None:
    """Affiche l'en-tête du tableau de bord."""
    st.set_page_config(
        page_title="Tableau de bord Business Intelligence",
        layout="wide",
    )

    st.title("Tableau de bord Business Intelligence")
    st.caption("Pipeline automatisé de reporting CSV et Excel")


def render_business_summary(df: pd.DataFrame | None, figures: list[Path]) -> None:
    """Affiche un résumé business concis."""
    st.subheader("Résumé exécutif")

    if df is None:
        st.warning(
            "Aucun fichier KPI trouvé. Lancez d'abord le pipeline ou générez "
            "dashboards/data/kpi_data.csv."
        )
    else:
        st.success(
            f"Fichier KPI chargé avec {len(df):,} lignes et {len(df.columns)} colonnes."
        )

    st.info(f"{len(figures)} visualisation(s) business disponible(s).")


def render_figures(figures: list[Path]) -> None:
    """Affiche les figures générées dans une grille à deux colonnes."""
    st.subheader("Visualisations business")

    if not figures:
        st.warning("Aucune figure trouvée. Lancez d'abord le pipeline.")
        return

    for index in range(0, len(figures), 2):
        cols = st.columns(2)

        for col, fig_path in zip(cols, figures[index : index + 2]):
            with col:
                title = FIGURE_TITLES.get(
                    fig_path.stem,
                    fig_path.stem.replace("_", " ").title(),
                )
                with st.container(border=True):
                    st.markdown(f"**{title}**")
                    image = Image.open(fig_path)
                    st.image(image, use_container_width=True)


def render_data_preview(df: pd.DataFrame | None) -> None:
    """Affiche un aperçu du fichier KPI."""
    if df is None:
        return

    st.subheader("Aperçu du fichier KPI")
    st.dataframe(df.head(20), use_container_width=True)


def main() -> None:
    """Lance le dashboard Streamlit."""
    render_header()

    figures = load_figures()
    df = load_kpi_data()

    render_sidebar_debug(df)
    render_business_kpis(df)
    st.divider()

    render_business_summary(df, figures)
    st.divider()

    render_figures(figures)
    st.divider()

    render_data_preview(df)


if __name__ == "__main__":
    main()

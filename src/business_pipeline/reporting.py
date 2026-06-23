from __future__ import annotations

from pathlib import Path

import pandas as pd


def _read_csv(path: Path) -> pd.DataFrame:
    if path.exists():
        return pd.read_csv(path)
    return pd.DataFrame()


def _count_rows(path: Path) -> int:
    if not path.exists():
        return 0
    return len(pd.read_csv(path))


def _format_currency(value: float) -> str:
    return f"{value:,.2f} EUR".replace(",", " ")


def _kpi_value(kpi_summary: pd.DataFrame, name: str, default: float = 0) -> float:
    if kpi_summary.empty:
        return default
    rows = kpi_summary.loc[kpi_summary["kpi"] == name, "value"]
    return float(rows.iloc[0]) if not rows.empty else default


def generate_business_report(
    raw_dir: str | Path,
    clean_dir: str | Path,
    exports_dir: str | Path,
    reports_dir: str | Path,
) -> Path:
    raw_dir = Path(raw_dir)
    clean_dir = Path(clean_dir)
    exports_dir = Path(exports_dir)
    reports_dir = Path(reports_dir)
    reports_dir.mkdir(parents=True, exist_ok=True)

    validation = _read_csv(exports_dir / "validation_summary.csv")
    kpi_summary = _read_csv(exports_dir / "kpi_summary.csv")
    channel_performance = _read_csv(exports_dir / "channel_performance.csv")
    top_products = _read_csv(exports_dir / "top_products.csv")

    raw_orders = _count_rows(raw_dir / "orders.csv")
    clean_orders = _count_rows(clean_dir / "clean_orders.csv")
    invalid_orders = _count_rows(clean_dir / "invalid" / "invalid_orders.csv")
    invalid_customers = _count_rows(clean_dir / "invalid" / "invalid_customers.csv")
    invalid_products = _count_rows(clean_dir / "invalid" / "invalid_products.csv")
    invalid_returns = _count_rows(clean_dir / "invalid" / "invalid_returns.csv")
    rejected_rows = invalid_orders + invalid_customers + invalid_products + invalid_returns

    total_revenue = _kpi_value(kpi_summary, "total_revenue")
    total_orders = _kpi_value(kpi_summary, "total_orders")
    average_order_value = _kpi_value(kpi_summary, "average_order_value")
    return_rate = _kpi_value(kpi_summary, "return_rate")

    lines = [
        "# Rapport business automatise",
        "",
        "## Probleme resolu",
        "",
        "Une PME e-commerce recoit plusieurs exports CSV issus de ses outils de vente,",
        "clients, produits et retours. Le traitement manuel est long, repetitif et expose",
        "les reportings a des erreurs de saisie, de format et de calcul.",
        "",
        "## Resultat attendu",
        "",
        "- Des fichiers CSV nettoyes et reutilisables.",
        "- Un fichier Excel client avec les KPI et les donnees consolidees.",
        "- Un rapport lisible qui signale les anomalies et resume la performance.",
        "- Des graphiques prets a integrer dans un reporting.",
        "",
        "## Resume d'execution",
        "",
        f"- Commandes analysees : {raw_orders:.0f}",
        f"- Commandes valides apres nettoyage : {clean_orders:.0f}",
        f"- Lignes rejetees ou a verifier : {rejected_rows:.0f}",
        f"- Chiffre d'affaires calcule : {_format_currency(total_revenue)}",
        f"- Nombre de commandes uniques : {total_orders:.0f}",
        f"- Panier moyen : {_format_currency(average_order_value)}",
        f"- Taux de retour : {return_rate:.2%}",
        "",
        "## Controle qualite des fichiers sources",
        "",
    ]

    if validation.empty:
        lines.append("Aucun resume de validation disponible.")
    else:
        lines.append(validation.fillna("").to_markdown(index=False, tablefmt="github"))

    lines.extend(["", "## Performance par canal", ""])
    if channel_performance.empty:
        lines.append("Aucun KPI canal disponible.")
    else:
        lines.append(
            channel_performance.to_markdown(
                index=False,
                tablefmt="github",
                floatfmt=".2f",
            )
        )

    lines.extend(["", "## Top produits", ""])
    if top_products.empty:
        lines.append("Aucun top produit disponible.")
    else:
        lines.append(
            top_products.head(10).to_markdown(
                index=False,
                tablefmt="github",
                floatfmt=".2f",
            )
        )

    lines.extend(
        [
            "",
            "## Fichiers generes",
            "",
            "- `data/clean/clean_orders.csv`",
            "- `data/clean/clean_customers.csv`",
            "- `data/clean/clean_products.csv`",
            "- `data/clean/clean_returns.csv`",
            "- `data/clean/invalid/`",
            "- `data/exports/client_report.xlsx`",
            "- `data/exports/kpi_summary.csv`",
            "- `dashboards/figures/`",
            "",
            "## Ce que ce projet demontre",
            "",
            "Ce pipeline montre une capacite a transformer des exports CSV bruts en",
            "livrables exploitables par une equipe business : nettoyage, controle qualite,",
            "consolidation, calcul de KPI, export Excel et rapport reproductible.",
            "",
        ]
    )

    output_path = reports_dir / "business_report.md"
    output_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"Business report exported to: {output_path}")
    return output_path

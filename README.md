# Automatisation CSV / Excel pour reporting business

Projet vitrine freelance : pipeline Python simple qui transforme des exports CSV bruts en fichiers nettoyes, controles et prets pour reporting.

Positionnement : **Freelance Python & Data Automation — j'aide les entreprises a automatiser leurs fichiers Excel/CSV, nettoyer leurs donnees, consolider leurs exports et generer des rapports fiables.**

Pipeline d'automatisation de bout en bout conçu pour ingérer, nettoyer et consolider des données d'entreprise complexes (fichiers plats, exports hétérogènes) afin de générer des rapports de Business Intelligence fiables.

Positionnement : **Data Analytics & Automation — Transformer des données brutes en outils de pilotage stratégique.**

## Aperçu des Livrables Générés

Voici les résultats produits automatiquement par le pipeline en quelques secondes :

![Dashboard Looker](docs/assets/looker_dashboard.png)

![Tableau de bord Streamlit](docs/assets/streamlit_dashboard.png)

![Fichier Excel client](docs/assets/excel_report.png)

Voici le lien pour le fichier de rapport business complet : [business_report.md](reports/business_report.md)

## Business use case

Une PME e-commerce exporte regulierement des donnees depuis plusieurs outils : commandes, clients, produits, retours, stock et campagnes marketing.

Avant automatisation, le reporting demande des manipulations manuelles dans Excel :

- verifier les colonnes et fichiers recus ;
- supprimer ou isoler les lignes invalides ;
- harmoniser les statuts, dates, devises et montants ;
- consolider les donnees commandes / produits / clients ;
- calculer les KPI business ;
- produire un fichier Excel partageable.

Ce projet automatise ce workflow de bout en bout.

## Probleme resolu

Les exports CSV contiennent des erreurs classiques :

- emails invalides ;
- quantites ou prix incoherents ;
- statuts ecrits dans des formats differents ;
- lignes dupliquees ;
- dates non exploitables ;
- revenus a recalculer ;
- retours clients a integrer dans le reporting.

Le pipeline nettoie les donnees, isole les lignes a verifier et genere des fichiers fiables.

## Resultat attendu

Apres execution, le projet produit :

- des CSV nettoyes dans `data/clean/` ;
- les lignes rejetees dans `data/clean/invalid/` ;
- un resume de controle qualite dans `data/exports/validation_summary.csv` ;
- des KPI dans `data/exports/` ;
- un fichier Excel client dans `data/exports/client_report.xlsx` ;
- un rapport business dans `reports/business_report.md` ;
- des graphiques dans `dashboards/figures/` ;
- des logs lisibles dans `logs/pipeline.log`.

## Exemple d'entree

Extrait de `data/sample/orders.csv` :

```csv
order_id,customer_id,product_id,order_date,quantity,channel,currency,status,unit_price,discount_pct,revenue
ORD-001,CUST-001,PROD-001,2026-02-01,2,Shopify,EUR,Paid,120,10,216
ORD-003,CUST-003,PROD-003,2026-02-05,0,Retail,EUR,paid,50,0,0
```

La deuxieme ligne est isolee car la quantite est egale a zero.

## Exemple de sortie

Le fichier `data/exports/client_report.xlsx` contient plusieurs onglets :

- KPI Summary ;
- Monthly Revenue ;
- Channel Performance ;
- Top Products ;
- Top Categories ;
- Validation ;
- Clean Orders ;
- Clean Customers ;
- Clean Products.

Le rapport Markdown `reports/business_report.md` resume les volumes traites, les anomalies detectees et les KPI principaux.

## Stack technique

- Python
- Pandas
- OpenPyXL
- Matplotlib
- Typer
- Pytest
- YAML
- Bash

## Comment lancer le projet

Installer les dependances :

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
```

Lancer le pipeline complet :

```bash
./run_project.sh
```

Ou lancer directement la CLI :

```bash
PYTHONPATH=src python -m business_pipeline.cli run --stage all -v
```

Lancer uniquement une etape :

```bash
PYTHONPATH=src python -m business_pipeline.cli validate
PYTHONPATH=src python -m business_pipeline.cli clean
PYTHONPATH=src python -m business_pipeline.cli kpi
PYTHONPATH=src python -m business_pipeline.cli plot
PYTHONPATH=src python -m business_pipeline.cli report
```

Utiliser le petit jeu de donnees d'exemple :

```bash
DATA_RAW_DIR=data/sample PYTHONPATH=src python -m business_pipeline.cli run --stage all -v
```

Lancer les tests :

```bash
PYTHONPATH=src pytest
```

## Structure du projet

```text
data/raw/                 CSV bruts plus volumineux
data/sample/              petit exemple fictif lisible rapidement
data/clean/               CSV nettoyes
data/clean/invalid/       lignes rejetees ou a verifier
data/exports/             KPI, Excel client, controles qualite
dashboards/figures/       graphiques generes
reports/                  rapport business automatise
src/business_pipeline/    code Python du pipeline
tests/                    tests unitaires et integration
```

## Ce que ce projet demontre pour un client

- Je peux automatiser un traitement CSV/Excel repetitif.
- Je peux nettoyer des donnees business imparfaites.
- Je peux isoler les erreurs au lieu de les masquer.
- Je peux consolider plusieurs exports en indicateurs exploitables.
- Je peux livrer un workflow reproductible avec logs, tests et documentation.
- Je peux transformer un besoin metier simple en script Python utilisable.

## Description courte

Pipeline Python de data automation pour PME : nettoyage de CSV, controle qualite, consolidation, calcul de KPI, export Excel client et rapport business automatique.

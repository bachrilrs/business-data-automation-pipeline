# Rapport business automatise

## Probleme resolu

Une PME e-commerce recoit plusieurs exports CSV issus de ses outils de vente,
clients, produits et retours. Le traitement manuel est long, repetitif et expose
les reportings a des erreurs de saisie, de format et de calcul.

## Resultat attendu

- Des fichiers CSV nettoyes et reutilisables.
- Un fichier Excel client avec les KPI et les donnees consolidees.
- Un rapport lisible qui signale les anomalies et resume la performance.
- Des graphiques prets a integrer dans un reporting.

## Resume d'execution

- Commandes analysees : 50300
- Commandes valides apres nettoyage : 48614
- Lignes rejetees ou a verifier : 1497
- Chiffre d'affaires calcule : 17 440 745.58 EUR
- Nombre de commandes uniques : 48614
- Panier moyen : 358.76 EUR
- Taux de retour : 4.36%

## Controle qualite des fichiers sources

| file                    | status   |   rows |   columns | missing_columns   |   duplicate_rows |   empty_cells |
|-------------------------|----------|--------|-----------|-------------------|------------------|---------------|
| customers.csv           | ok       |   8080 |         8 |                   |               80 |            20 |
| orders.csv              | ok       |  50300 |        11 |                   |              300 |           101 |
| products.csv            | ok       |    520 |         6 |                   |               20 |             0 |
| returns.csv             | ok       |   2200 |         5 |                   |                0 |             2 |
| stock.csv               | ok       |    500 |         4 |                   |                0 |             0 |
| marketing_campaigns.csv | ok       |    120 |         7 |                   |                0 |            10 |

## Performance par canal

| channel     |    revenue |   orders |   avg_order_value |
|-------------|------------|----------|-------------------|
| Shopify     | 9044041.71 |    25294 |            357.56 |
| Amazon      | 3844476.44 |    10584 |            363.23 |
| Marketplace | 2066265.62 |     5809 |            355.70 |
| Retail      | 1409446.91 |     3953 |            356.55 |
| B2B         | 1076514.90 |     2974 |            361.98 |

## Top produits

| product_id   | product_name   |   revenue |   quantity_sold |   orders |
|--------------|----------------|-----------|-----------------|----------|
| PROD-0278    | Product 278    |  90356.43 |             398 |      126 |
| PROD-0190    | Product 190    |  82473.28 |             348 |      110 |
| PROD-0100    | Product 100    |  82008.23 |             353 |      114 |
| PROD-0154    | Product 154    |  80812.04 |             391 |      120 |
| PROD-0104    | Product 104    |  80105.27 |             337 |      121 |
| PROD-0112    | Product 112    |  77072.63 |             372 |      125 |
| PROD-0227    | Product 227    |  76522.21 |             354 |      118 |
| PROD-0399    | Product 399    |  75838.36 |             326 |      106 |
| PROD-0150    | Product 150    |  75611.69 |             316 |      105 |
| PROD-0140    | Product 140    |  75403.88 |             352 |      112 |

## Fichiers generes

- `data/clean/clean_orders.csv`
- `data/clean/clean_customers.csv`
- `data/clean/clean_products.csv`
- `data/clean/clean_returns.csv`
- `data/clean/invalid/`
- `data/exports/client_report.xlsx`
- `data/exports/kpi_summary.csv`
- `dashboards/figures/`

## Ce que ce projet demontre

Ce pipeline montre une capacite a transformer des exports CSV bruts en
livrables exploitables par une equipe business : nettoyage, controle qualite,
consolidation, calcul de KPI, export Excel et rapport reproductible.

# Business Data Automation Pipeline

Portfolio project: automated business data pipeline for e-commerce / PME reporting.

## Goal

Transform messy operational CSV files into reliable, clean and exploitable business datasets.

Raw data includes:

- orders
- customers
- products
- returns
- marketing campaigns
- stock

## Business problems demonstrated

- duplicate records
- missing values
- invalid emails
- negative prices / quantities
- inconsistent statuses
- orphan orders
- unreliable KPI reporting

## Target workflow

```text
Raw CSV files
→ data validation
→ cleaning
→ consolidation
→ KPI generation
→ clean exports
→ dashboard-ready datasets
```

## Stack

Python • Pandas • PostgreSQL • Docker • Bash • Pytest

## Next steps

- implement validation rules
- build cleaning pipeline
- generate KPI exports
- add Docker execution
- add tests

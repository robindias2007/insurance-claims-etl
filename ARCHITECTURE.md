# Architecture — Insurance Claims ETL

```mermaid
flowchart LR
    A[S3 CSV] --> B[Python Ingest]
    B --> C[Postgres Staging]
    C --> D[dbt Staging]
    D --> E[dbt Marts]
    E --> F[Analytics]
```

## Components

- **S3 CSV** — Raw claims data files landing in S3 bucket
- **Python Ingest** — Python script that reads CSVs and loads them into Postgres
- **Postgres Staging** — Raw data loaded into staging schema for transformation
- **dbt Staging** — dbt models that clean and standardise raw data
- **dbt Marts** — Business-level aggregated models for reporting
- **Analytics** — Downstream BI tools and dashboards consuming mart tables

# Insurance Claims ETL Pipeline

End-to-end ETL pipeline for UK motor insurance claims data. Ingests CSV files from S3, loads into PostgreSQL staging tables, then transforms through dbt into a dimensional model ready for analytics.

## Architecture

```
S3 (landing/)          Python Ingest          PostgreSQL              dbt
┌──────────┐          ┌──────────────┐       ┌────────────┐       ┌──────────────┐
│ policies │──────────│  ingest.py   │──────▶│  staging   │──────▶│  stg_*       │
│ claims   │  boto3   │  - validate  │ COPY  │  raw_*     │       │  dim_*       │
│ payments │──────────│  - schema    │──────▶│  tables    │──────▶│  fact_claims │
└──────────┘          └──────────────┘       └────────────┘       │  metrics     │
                                                                   └──────────────┘
```

## What It Does

1. **Ingest** — Python script pulls CSV from S3, validates schema against expected columns, bulk-loads to Postgres staging using COPY
2. **Stage** — dbt views cast types and filter nulls
3. **Transform** — Fact table joins claims with payment aggregates; dim table enriches policies with derived status
4. **Metrics** — Monthly summary by region and claim type with rejection rates

## Tech Stack

- Python 3.12 (boto3, psycopg2)
- PostgreSQL 16
- dbt-core + dbt-postgres
- AWS S3

## Project Structure

```
├── scripts/
│   └── ingest.py              # S3 → Postgres loader
├── dbt/
│   ├── models/staging/        # Type casting views
│   ├── models/marts/          # Fact + dim tables
│   ├── tests/                 # Data contracts
│   └── dbt_project.yml
└── sample_data/               # Small representative files
```

## How to Run

```bash
# 1. Set up Postgres
createdb dataeng
psql -d dataeng -c "CREATE SCHEMA IF NOT EXISTS staging;"

# 2. Run ingestion
pip install boto3 psycopg2-binary
python scripts/ingest.py

# 3. Run dbt
cd dbt
dbt run
dbt test
```

## Data Quality Tests

- `assert_no_negative_claims` — claim amounts must be positive
- `assert_settlement_days_reasonable` — no negative settlement durations
- Schema tests: unique claim_id, not_null on FKs, accepted_values on status

## Lessons Learned

- COPY is ~10x faster than INSERT for bulk loads. Even 500K rows loads in seconds.
- Separating ingestion from transformation lets you re-run dbt without re-pulling from S3.
- Having staging as TEXT columns means you catch type issues in dbt rather than failing on load.

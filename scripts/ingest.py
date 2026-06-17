import boto3
import psycopg2
from io import StringIO
import csv
from datetime import datetime

S3_BUCKET = "insurance-claims-raw-dea"
S3_PREFIX = "landing/"
DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "dbname": "dataeng",
    "user": "postgres",
    "password": "YOUR_PASSWORD",
}

EXPECTED_SCHEMAS = {
    "policies": ["policy_id", "customer_id", "policy_type", "start_date", "end_date", "premium", "status"],
    "claims": ["claim_id", "policy_id", "claim_date", "claim_type", "claim_amount", "status", "region"],
    "payments": ["payment_id", "claim_id", "payment_date", "amount", "payment_method"],
}


def get_s3_csv(bucket, key):
    """Download CSV from S3 and return as string."""
    s3 = boto3.client("s3", region_name="eu-west-1")
    obj = s3.get_object(Bucket=bucket, Key=key)
    return obj["Body"].read().decode("utf-8")


def validate_schema(csv_text, table_name):
    """Check CSV headers match expected schema."""
    reader = csv.reader(StringIO(csv_text))
    headers = next(reader)
    expected = EXPECTED_SCHEMAS[table_name]
    if headers != expected:
        raise ValueError(f"Schema mismatch for {table_name}: got {headers}, expected {expected}")
    print(f"  ✓ Schema valid: {table_name} ({len(expected)} columns)")


def load_to_staging(csv_text, table_name, conn):
    """Create staging table and bulk load with COPY."""
    cur = conn.cursor()
    source_file = f"s3://{S3_BUCKET}/{S3_PREFIX}{table_name}.csv"

    # Drop and recreate staging table
    cur.execute(f"DROP TABLE IF EXISTS staging.raw_{table_name} CASCADE")
    cols = EXPECTED_SCHEMAS[table_name]
    col_defs = ", ".join(f"{c} TEXT" for c in cols)
    cur.execute(f"""
        CREATE TABLE staging.raw_{table_name} (
            {col_defs},
            loaded_at TIMESTAMP DEFAULT NOW(),
            source_file TEXT DEFAULT '{source_file}'
        )
    """)

    # Bulk load with COPY (skip header)
    reader = StringIO(csv_text)
    next(reader)  # skip header
    cur.copy_expert(
        f"COPY staging.raw_{table_name} ({', '.join(cols)}) FROM STDIN WITH CSV",
        reader,
    )
    cur.execute(f"SELECT count(*) FROM staging.raw_{table_name}")
    count = cur.fetchone()[0]
    print(f"  ✓ Loaded {count:,} rows into staging.raw_{table_name}")

    conn.commit()
    cur.close()


def main():
    print(f"=== Insurance Claims Ingestion ===")
    print(f"Source: s3://{S3_BUCKET}/{S3_PREFIX}")
    print(f"Started: {datetime.utcnow().isoformat()}Z\n")

    conn = psycopg2.connect(**DB_CONFIG)
    cur = conn.cursor()
    cur.execute("CREATE SCHEMA IF NOT EXISTS staging")
    conn.commit()
    cur.close()

    for table_name in EXPECTED_SCHEMAS:
        key = f"{S3_PREFIX}{table_name}.csv"
        print(f"Processing {table_name}...")
        csv_text = get_s3_csv(S3_BUCKET, key)
        validate_schema(csv_text, table_name)
        load_to_staging(csv_text, table_name, conn)
        print()

    conn.close()
    print("=== Ingestion complete ===")


if __name__ == "__main__":
    main()

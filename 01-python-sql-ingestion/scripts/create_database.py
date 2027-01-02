import argparse
from datetime import datetime
from pathlib import Path

import duckdb


parser = argparse.ArgumentParser()
parser.add_argument("--service", default="yellow")
parser.add_argument("--year", type=int, default=2026)
parser.add_argument("--month", type=int, default=1)
args = parser.parse_args()

if not 1 <= args.month <= 12:
    parser.error("--month must be between 1 and 12")

filename = f"{args.service}_tripdata_{args.year}-{args.month:02d}.parquet"

data_dir = Path("01-python-sql-ingestion/data")
taxi_file = data_dir / filename
zones_file = data_dir / "taxi_zone_lookup.csv"

if not taxi_file.exists():
    raise FileNotFoundError(f"Taxi data not found: {taxi_file}")

if not zones_file.exists():
    raise FileNotFoundError(f"Zone lookup data not found: {zones_file}")

if args.month == 12:
    end_date = datetime(args.year + 1, 1, 1)
else:
    end_date = datetime(args.year, args.month + 1, 1)

start_date = datetime(args.year, args.month, 1)

con = duckdb.connect("taxi_rides.duckdb")

try:
    con.execute("BEGIN TRANSACTION")

    # Create the table with the source Parquet schema if necessary.
    con.execute("""
        CREATE TABLE IF NOT EXISTS yellow_taxi_data AS
        SELECT *
        FROM read_parquet(?)
        LIMIT 0
    """, [str(taxi_file)])

    # Add source-month metadata to support safe reruns.
    con.execute("""
        ALTER TABLE yellow_taxi_data
        ADD COLUMN IF NOT EXISTS source_year INTEGER
    """)

    con.execute("""
        ALTER TABLE yellow_taxi_data
        ADD COLUMN IF NOT EXISTS source_month INTEGER
    """)

    con.execute("""
        ALTER TABLE yellow_taxi_data
        ADD COLUMN IF NOT EXISTS source_service VARCHAR
    """)

    # Migrate existing January 2026 records from the old schema.
    con.execute("""
        UPDATE yellow_taxi_data
        SET
            source_year = 2026,
            source_month = 1,
            source_service = 'yellow'
        WHERE source_year IS NULL
    """)

    # Remove only the partition being reloaded.
    con.execute("""
        DELETE FROM yellow_taxi_data
        WHERE source_year = ?
          AND source_month = ?
          AND source_service = ?
    """, [args.year, args.month, args.service])

    # Insert the current source file with its partition metadata.
    con.execute("""
        INSERT INTO yellow_taxi_data
        SELECT
            *,
            ? AS source_year,
            ? AS source_month,
            ? AS source_service
        FROM read_parquet(?)
    """, [
        args.year,
        args.month,
        args.service,
        str(taxi_file),
    ])

    # Refresh the shared zone lookup table.
    con.execute("""
        CREATE OR REPLACE TABLE taxi_zone_lookup AS
        SELECT *
        FROM read_csv_auto(?)
    """, [str(zones_file)])

    taxi_count = con.execute("""
        SELECT COUNT(*)
        FROM yellow_taxi_data
        WHERE source_year = ?
          AND source_month = ?
          AND source_service = ?
    """, [args.year, args.month, args.service]).fetchone()[0]

    zone_count = con.execute(
        "SELECT COUNT(*) FROM taxi_zone_lookup"
    ).fetchone()[0]

    con.execute("COMMIT")

    print(f"Service: {args.service}")
    print(f"Period: {args.year}-{args.month:02d}")
    print(f"Taxi records loaded: {taxi_count:,}")
    print(f"Zone records loaded: {zone_count:,}")

except Exception:
    con.execute("ROLLBACK")
    raise

finally:
    con.close()

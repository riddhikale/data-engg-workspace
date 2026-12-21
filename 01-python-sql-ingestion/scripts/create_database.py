
import argparse
import duckdb
from pathlib import Path

parser = argparse.ArgumentParser()

parser.add_argument("--service", default="yellow")
parser.add_argument("--year", default="2026")
parser.add_argument("--month", default="01")

args = parser.parse_args()

filename = f"{args.service}_tripdata_{args.year}-{args.month}.parquet"

data_dir = Path("01-python-sql-ingestion/data")

taxi_file = data_dir / filename
zones_file = data_dir / "taxi_zone_lookup.csv"

if not taxi_file.exists():
    raise FileNotFoundError(f"Taxi data not found: {taxi_file}")

if not zones_file.exists():
    raise FileNotFoundError(f"Zone lookup data not found: {zones_file}")

con = duckdb.connect("taxi_rides.duckdb")

con.execute("""
    CREATE OR REPLACE TABLE yellow_taxi_data AS
    SELECT *
    FROM read_parquet(?)
""", [str(taxi_file)])

con.execute("""
    CREATE OR REPLACE TABLE taxi_zone_lookup AS
    SELECT *
    FROM read_csv_auto(?)
""", [str(zones_file)])

taxi_count = con.execute(
    "SELECT COUNT(*) FROM yellow_taxi_data"
).fetchone()[0]

zone_count = con.execute(
    "SELECT COUNT(*) FROM taxi_zone_lookup"
).fetchone()[0]

print(f"Service: {args.service}")
print(f"Period: {args.year}-{args.month}")
print(f"Taxi records loaded: {taxi_count:,}")
print(f"Zone records loaded: {zone_count:,}")

con.close()

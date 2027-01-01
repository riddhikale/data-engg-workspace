
import argparse
from datetime import datetime

import duckdb


parser = argparse.ArgumentParser()
parser.add_argument("--year", type=int, required=True)
parser.add_argument("--month", type=int, required=True)
args = parser.parse_args()

if not 1 <= args.month <= 12:
    parser.error("--month must be between 1 and 12")

start_date = datetime(args.year, args.month, 1)

if args.month == 12:
    end_date = datetime(args.year + 1, 1, 1)
else:
    end_date = datetime(args.year, args.month + 1, 1)

DATABASE_PATH = "taxi_rides.duckdb"

con = duckdb.connect(DATABASE_PATH, read_only=True)
failures = []


def check(name, passed, details):
    status = "PASS" if passed else "FAIL"
    print(f"[{status}] {name}: {details}")

    if not passed:
        failures.append(name)


try:
    print("RAW DATA QUALITY CHECKS")
    print(f"Validation period: {args.year}-{args.month:02d}")

    tables = [
        "yellow_taxi_data",
        "taxi_zone_lookup",
    ]

    for table in tables:
        count = con.execute(
            f"SELECT COUNT(*) FROM {table}"
        ).fetchone()[0]

        check(
            f"{table} is not empty",
            count > 0,
            f"{count:,} records",
        )

    required_columns = [
        "tpep_pickup_datetime",
        "tpep_dropoff_datetime",
        "trip_distance",
        "PULocationID",
        "DOLocationID",
        "fare_amount",
        "total_amount",
    ]

    for column in required_columns:
        null_count = con.execute(
            f'SELECT COUNT(*) FROM yellow_taxi_data '
            f'WHERE "{column}" IS NULL'
        ).fetchone()[0]

        check(
            f"{column} has no nulls",
            null_count == 0,
            f"{null_count:,} nulls",
        )

    taxi_duplicates = con.execute("""
        SELECT COUNT(*)
        FROM (
            SELECT *
            FROM yellow_taxi_data
            GROUP BY ALL
            HAVING COUNT(*) > 1
        )
    """).fetchone()[0]

    check(
        "No duplicate taxi records",
        taxi_duplicates == 0,
        f"{taxi_duplicates:,} duplicate groups",
    )

    zone_duplicates = con.execute("""
        SELECT COUNT(*) - COUNT(DISTINCT LocationID)
        FROM taxi_zone_lookup
    """).fetchone()[0]

    check(
        "No duplicate taxi LocationIDs",
        zone_duplicates == 0,
        f"{zone_duplicates:,} duplicates",
    )

    invalid_timestamps = con.execute("""
        SELECT COUNT(*)
        FROM yellow_taxi_data
        WHERE tpep_dropoff_datetime < tpep_pickup_datetime
    """).fetchone()[0]

    check(
        "Valid trip timestamps",
        invalid_timestamps == 0,
        f"{invalid_timestamps:,} invalid records",
    )

    negative_distances = con.execute("""
        SELECT COUNT(*)
        FROM yellow_taxi_data
        WHERE trip_distance < 0
    """).fetchone()[0]

    check(
        "Non-negative trip distances",
        negative_distances == 0,
        f"{negative_distances:,} invalid records",
    )

    outside_period = con.execute("""
        SELECT COUNT(*)
        FROM yellow_taxi_data
        WHERE tpep_pickup_datetime < ?
           OR tpep_pickup_datetime >= ?
    """, [start_date, end_date]).fetchone()[0]

    print(
        f"[INFO] Pickup records outside "
        f"{args.year}-{args.month:02d}: {outside_period:,}"
    )

    negative_fares = con.execute("""
        SELECT COUNT(*)
        FROM yellow_taxi_data
        WHERE fare_amount < 0
    """).fetchone()[0]

    print(f"[INFO] Negative fare records: {negative_fares:,}")

finally:
    con.close()


print("\nVALIDATION SUMMARY")

if failures:
    print(f"Failed checks: {len(failures)}")

    for failure in failures:
        print(f"- {failure}")

    raise SystemExit(1)

print("All critical raw-data checks passed.")

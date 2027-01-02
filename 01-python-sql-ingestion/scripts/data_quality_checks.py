import argparse
from datetime import datetime

import duckdb


parser = argparse.ArgumentParser()
parser.add_argument("--year", type=int, required=True)
parser.add_argument("--month", type=int, required=True)
parser.add_argument("--service", default="yellow")
args = parser.parse_args()

if not 1 <= args.month <= 12:
    parser.error("--month must be between 1 and 12")

start_date = datetime(args.year, args.month, 1)

if args.month == 12:
    end_date = datetime(args.year + 1, 1, 1)
else:
    end_date = datetime(args.year, args.month + 1, 1)

con = duckdb.connect("taxi_rides.duckdb", read_only=True)
failures = []


def check(name, passed, details):
    status = "PASS" if passed else "FAIL"
    print(f"[{status}] {name}: {details}")

    if not passed:
        failures.append(name)


try:
    print("RAW DATA QUALITY CHECKS")
    print(f"Validation period: {args.year}-{args.month:02d}")
    print(f"Service: {args.service}")

    partition_filter = """
        source_year = ?
        AND source_month = ?
        AND source_service = ?
    """

    partition_params = [
        args.year,
        args.month,
        args.service,
    ]

    taxi_count = con.execute(
        f"""
        SELECT COUNT(*)
        FROM yellow_taxi_data
        WHERE {partition_filter}
        """,
        partition_params,
    ).fetchone()[0]

    check(
        "Taxi source partition is not empty",
        taxi_count > 0,
        f"{taxi_count:,} records",
    )

    zone_count = con.execute(
        "SELECT COUNT(*) FROM taxi_zone_lookup"
    ).fetchone()[0]

    check(
        "Taxi zone lookup is not empty",
        zone_count > 0,
        f"{zone_count:,} records",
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
            f"""
            SELECT COUNT(*)
            FROM yellow_taxi_data
            WHERE {partition_filter}
              AND "{column}" IS NULL
            """,
            partition_params,
        ).fetchone()[0]

        check(
            f"{column} has no nulls",
            null_count == 0,
            f"{null_count:,} nulls",
        )

    taxi_duplicates = con.execute(
        f"""
        SELECT COUNT(*)
        FROM (
            SELECT *
            FROM yellow_taxi_data
            WHERE {partition_filter}
            GROUP BY ALL
            HAVING COUNT(*) > 1
        )
        """,
        partition_params,
    ).fetchone()[0]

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

    invalid_timestamps = con.execute(
        f"""
        SELECT COUNT(*)
        FROM yellow_taxi_data
        WHERE {partition_filter}
          AND tpep_dropoff_datetime < tpep_pickup_datetime
        """,
        partition_params,
    ).fetchone()[0]

    check(
        "Valid trip timestamps",
        invalid_timestamps == 0,
        f"{invalid_timestamps:,} invalid records",
    )

    negative_distances = con.execute(
        f"""
        SELECT COUNT(*)
        FROM yellow_taxi_data
        WHERE {partition_filter}
          AND trip_distance < 0
        """,
        partition_params,
    ).fetchone()[0]

    check(
        "Non-negative trip distances",
        negative_distances == 0,
        f"{negative_distances:,} invalid records",
    )

    outside_period = con.execute(
        f"""
        SELECT COUNT(*)
        FROM yellow_taxi_data
        WHERE {partition_filter}
          AND (
              tpep_pickup_datetime < ?
              OR tpep_pickup_datetime >= ?
          )
        """,
        partition_params + [start_date, end_date],
    ).fetchone()[0]

    print(
        f"[INFO] Pickup records outside "
        f"{args.year}-{args.month:02d}: {outside_period:,}"
    )

    negative_fares = con.execute(
        f"""
        SELECT COUNT(*)
        FROM yellow_taxi_data
        WHERE {partition_filter}
          AND fare_amount < 0
        """,
        partition_params,
    ).fetchone()[0]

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

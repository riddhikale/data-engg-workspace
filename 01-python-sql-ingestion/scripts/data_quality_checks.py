
import duckdb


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

    # 1. Check non-empty tables
    tables = [
        "yellow_taxi_data",
        "taxi_zone_lookup",
        "github_issues"
    ]

    for table in tables:
        count = con.execute(
            f"SELECT COUNT(*) FROM {table}"
        ).fetchone()[0]

        check(
            f"{table} is not empty",
            count > 0,
            f"{count:,} records"
        )

    # 2. Check required taxi columns for nulls
    required_columns = [
        "tpep_pickup_datetime",
        "tpep_dropoff_datetime",
        "trip_distance",
        "PULocationID",
        "DOLocationID",
        "fare_amount",
        "total_amount"
    ]

    for column in required_columns:
        null_count = con.execute(
            f'SELECT COUNT(*) FROM yellow_taxi_data '
            f'WHERE "{column}" IS NULL'
        ).fetchone()[0]

        check(
            f"{column} has no nulls",
            null_count == 0,
            f"{null_count:,} nulls"
        )

        # 3. Check duplicate records and IDs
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
        f"{taxi_duplicates:,} duplicate groups"
    )

    zone_duplicates = con.execute("""
        SELECT COUNT(*) - COUNT(DISTINCT LocationID)
        FROM taxi_zone_lookup
    """).fetchone()[0]

    check(
        "No duplicate taxi LocationIDs",
        zone_duplicates == 0,
        f"{zone_duplicates:,} duplicates"
    )

    github_duplicates = con.execute("""
        SELECT COUNT(*) - COUNT(DISTINCT id)
        FROM github_issues
    """).fetchone()[0]

    check(
        "No duplicate GitHub issue IDs",
        github_duplicates == 0,
        f"{github_duplicates:,} duplicates"
    )

    # 4. Check valid taxi values
    invalid_timestamps = con.execute("""
        SELECT COUNT(*)
        FROM yellow_taxi_data
        WHERE tpep_dropoff_datetime < tpep_pickup_datetime
    """).fetchone()[0]

    check(
        "Valid trip timestamps",
        invalid_timestamps == 0,
        f"{invalid_timestamps:,} invalid records"
    )

    negative_distances = con.execute("""
        SELECT COUNT(*)
        FROM yellow_taxi_data
        WHERE trip_distance < 0
    """).fetchone()[0]

    check(
        "Non-negative trip distances",
        negative_distances == 0,
        f"{negative_distances:,} invalid records"
    )

    # 5. Report unexpected date ranges
    outside_january = con.execute("""
        SELECT COUNT(*)
        FROM yellow_taxi_data
        WHERE tpep_pickup_datetime < TIMESTAMP '2026-01-01'
           OR tpep_pickup_datetime >= TIMESTAMP '2026-02-01'
    """).fetchone()[0]

    print(
        f"[INFO] Pickup records outside January 2026: "
        f"{outside_january:,}"
    )

    # 6. Report negative fares (not automatically failures)
    negative_fares = con.execute("""
        SELECT COUNT(*)
        FROM yellow_taxi_data
        WHERE fare_amount < 0
    """).fetchone()[0]

    print(f"[INFO] Negative fare records: {negative_fares:,}")

finally:
    con.close()


# 7. Fail fast if critical checks fail
print("\nVALIDATION SUMMARY")

if failures:
    print(f"Failed checks: {len(failures)}")

    for failure in failures:
        print(f"- {failure}")

    raise SystemExit(1)

print("All critical raw-data checks passed.")

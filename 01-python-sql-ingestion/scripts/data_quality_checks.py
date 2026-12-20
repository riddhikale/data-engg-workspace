import duckdb

con = duckdb.connect("taxi_rides.db")


def run_query(title, query):
    print(f"\n{title}")
    result = con.execute(query).fetchall()

    for row in result:
        print(row)


# 1. Check pickup date range
run_query("1. Pickup date range", """
    SELECT
        MIN(tpep_pickup_datetime),
        MAX(tpep_pickup_datetime)
    FROM yellow_taxi_data
""")

# 2. Check invalid passenger counts
run_query("2. Passenger count distribution", """
    SELECT
        passenger_count,
        COUNT(*) AS total_records
    FROM yellow_taxi_data
    GROUP BY passenger_count
    ORDER BY passenger_count
""")

# 3. Check unusual trip distances
run_query("3. Distance anomalies", """
    SELECT
        COUNT(*) AS total_records,
        SUM(CASE WHEN trip_distance <= 0 THEN 1 ELSE 0 END) AS zero_or_negative,
        SUM(CASE WHEN trip_distance > 100 THEN 1 ELSE 0 END) AS above_100_miles
    FROM yellow_taxi_data
""")

# 4. Check negative fares and amounts
run_query("4. Negative amount checks", """
    SELECT
        SUM(CASE WHEN fare_amount < 0 THEN 1 ELSE 0 END) AS negative_fares,
        SUM(CASE WHEN total_amount < 0 THEN 1 ELSE 0 END) AS negative_totals
    FROM yellow_taxi_data
""")

# 5. Check invalid trip durations
run_query("5. Trip duration checks", """
    SELECT
        SUM(CASE
            WHEN tpep_dropoff_datetime <= tpep_pickup_datetime
            THEN 1 ELSE 0
        END) AS invalid_duration_records
    FROM yellow_taxi_data
""")

con.close()
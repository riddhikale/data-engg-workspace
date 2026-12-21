import duckdb

con = duckdb.connect("taxi_rides.db")

def run_query(title, query):
    print(f"\n{title}")
    results = con.execute(query).fetchall()

    for row in results:
        print(row)

run_query("1. RAW vs CLEANED RECORD COUNT", """
    SELECT 'Raw' AS dataset, COUNT(*) AS records
    FROM yellow_taxi_data

    UNION ALL

    SELECT 'Cleaned', COUNT(*)
    FROM yellow_taxi_cleaned
""")

run_query("2. AVERAGE TRIP DISTANCE", """
    SELECT 'Raw', ROUND(AVG(trip_distance), 2)
    FROM yellow_taxi_data

    UNION ALL

    SELECT 'Cleaned', ROUND(AVG(trip_distance), 2)
    FROM yellow_taxi_cleaned
""")

run_query("3. AVERAGE FARE", """
    SELECT 'Raw', ROUND(AVG(fare_amount), 2)
    FROM yellow_taxi_data

    UNION ALL

    SELECT 'Cleaned', ROUND(AVG(fare_amount), 2)
    FROM yellow_taxi_cleaned
""")

run_query("4. AVERAGE TRIP DURATION (MINUTES)", """
    SELECT
        'Raw',
        ROUND(AVG(EPOCH(tpep_dropoff_datetime - tpep_pickup_datetime) / 60), 2)
    FROM yellow_taxi_data

    UNION ALL

    SELECT
        'Cleaned',
        ROUND(AVG(EPOCH(tpep_dropoff_datetime - tpep_pickup_datetime) / 60), 2)
    FROM yellow_taxi_cleaned
""")

con.close()



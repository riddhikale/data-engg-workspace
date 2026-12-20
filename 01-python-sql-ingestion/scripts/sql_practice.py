import duckdb

con = duckdb.connect("taxi_rides.db")

def run_query(title, query):
    print(f"\n{title}")
    result = con.execute(query).fetchall()

    for row in result:
        print(row)


# 1. Count trips by payment type
run_query("1. Trips by payment type", """
    SELECT payment_type, COUNT(*) AS total_trips
    FROM yellow_taxi_data
    GROUP BY payment_type
    ORDER BY total_trips DESC
""")

# 2. Average fare by passenger count
run_query("2. Average fare by passenger count", """
    SELECT passenger_count, AVG(fare_amount) AS avg_fare
    FROM yellow_taxi_data
    GROUP BY passenger_count
    ORDER BY passenger_count
""")

# 3. Longest trips
run_query("3. Longest trips", """
    SELECT trip_distance, fare_amount, total_amount
    FROM yellow_taxi_data
    ORDER BY trip_distance DESC
    LIMIT 10
""")

# 4. Trips by pickup date
run_query("4. Trips by pickup date", """
    SELECT CAST(tpep_pickup_datetime AS DATE) AS pickup_date,
           COUNT(*) AS total_trips
    FROM yellow_taxi_data
    GROUP BY pickup_date
    ORDER BY pickup_date
    LIMIT 10
""")

# 5. Average trip duration in minutes
run_query("5. Average trip duration", """
    SELECT AVG(
        EPOCH(tpep_dropoff_datetime - tpep_pickup_datetime) / 60
    ) AS avg_duration_minutes
    FROM yellow_taxi_data
""")

con.close()
import duckdb

con = duckdb.connect("taxi_rides.db")

def run_query(title, query):
    print(f"\n{title}")
    print(con.execute(query).fetchall())


# 1. Oldest pickup records
run_query("1. Oldest pickup records", """
    SELECT
        tpep_pickup_datetime,
        tpep_dropoff_datetime,
        trip_distance,
        fare_amount,
        total_amount
    FROM yellow_taxi_data
    ORDER BY tpep_pickup_datetime
    LIMIT 5
""")

# 2. Latest pickup records
run_query("2. Latest pickup records", """
    SELECT
        tpep_pickup_datetime,
        tpep_dropoff_datetime,
        trip_distance
    FROM yellow_taxi_data
    ORDER BY tpep_pickup_datetime DESC
    LIMIT 5
""")

# 3. Zero passenger records
run_query("3. Zero passenger records", """
    SELECT
        passenger_count,
        trip_distance,
        fare_amount,
        total_amount
    FROM yellow_taxi_data
    WHERE passenger_count = 0
    LIMIT 5
""")

# 4. Negative fare records
run_query("4. Negative fare records", """
    SELECT
        fare_amount,
        total_amount,
        trip_distance,
        payment_type
    FROM yellow_taxi_data
    WHERE fare_amount < 0
    LIMIT 10
""")

# 5. Invalid duration records
run_query("5. Invalid duration records", """
    SELECT
        tpep_pickup_datetime,
        tpep_dropoff_datetime,
        trip_distance,
        fare_amount
    FROM yellow_taxi_data
    WHERE tpep_dropoff_datetime <= tpep_pickup_datetime
    LIMIT 10
""")

con.close()
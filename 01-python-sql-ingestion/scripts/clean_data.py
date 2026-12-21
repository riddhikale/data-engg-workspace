import duckdb

con = duckdb.connect("taxi_rides.db")

#create cleaned january 2024 dataset
con.execute("""
    CREATE OR REPLACE TABLE yellow_taxi_cleaned AS
    SELECT *
    FROM yellow_taxi_data
    WHERE
        tpep_pickup_datetime >= TIMESTAMP '2024-01-01 00:00:00'
        AND tpep_pickup_datetime < TIMESTAMP '2024-02-01 00:00:00'
        AND tpep_dropoff_datetime > tpep_pickup_datetime
        AND trip_distance > 0
        AND fare_amount >= 0
        AND total_amount >= 0
""")

#compare raw and cleaned records
print("Raw records:")
print(con.execute("""
    SELECT COUNT(*) FROM yellow_taxi_data
""").fetchone()[0])

print("\nCleaned records:")
print(con.execute("""
    SELECT COUNT(*) FROM yellow_taxi_cleaned
""").fetchone()[0])

#check cleaned date range
print("\nCleaned date range:")
print(con.execute("""
    SELECT
        MIN(tpep_pickup_datetime),
        MAX(tpep_pickup_datetime)
    FROM yellow_taxi_cleaned
""").fetchone())

con.close()
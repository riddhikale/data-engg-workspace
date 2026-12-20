import duckdb

con = duckdb.connect("taxi_rides.db")

con.execute("""
    CREATE OR REPLACE TABLE yellow_taxi_data AS
    SELECT *
    FROM read_parquet(
        '01-python-sql-ingestion/data/yellow_tripdata_2024-01.parquet'
    )
""")

result = con.execute("""
    SELECT COUNT(*)
    FROM yellow_taxi_data
""").fetchone()

print("Total records loaded:", result[0])

con.close()
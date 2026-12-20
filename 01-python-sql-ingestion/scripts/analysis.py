import duckdb

file_path = "01-python-sql-ingestion/data/yellow_tripdata_2024-01.parquet"

#query 1: total trips
duckdb.sql(f"""
    SELECT COUNT(*) AS total_trips
    FROM read_parquet('{file_path}')
""").show()

#query 2: average fare
duckdb.sql(f"""
    SELECT AVG(fare_amount) AS average_fare
    FROM read_parquet('{file_path}')
""").show()

#query 3: total revenue
duckdb.sql(f"""
    SELECT SUM(total_amount) AS total_revenue
    FROM read_parquet('{file_path}')
""").show()
import duckdb

file_path = "01-python-sql-ingestion/data/yellow_tripdata_2024-01.parquet"

df = duckdb.read_parquet(file_path)

print("First 5 records:")
print(df.limit(5))

print("\nTotal records:")
total_records = df.count("*").fetchall()[0][0]
print(total_records)

#display column info
print("\nDataset schema:")
print(df.columns)
print(df.dtypes)
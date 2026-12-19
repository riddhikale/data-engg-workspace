import urllib.request

url = "https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2024-01.parquet"

output_path = "01-python-sql-ingestion/data/yellow_tripdata_2024-01.parquet"

print("Downloading NYC Yellow Taxi data...")

urllib.request.urlretrieve(url, output_path)

print("Download completed!")
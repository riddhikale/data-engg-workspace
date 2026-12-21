import argparse
import urllib.request
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("--service", default="yellow")
parser.add_argument("--year", default="2026")
parser.add_argument("--month", default="01")

args = parser.parse_args()

filename = f"{args.service}_tripdata_{args.year}-{args.month}.parquet"

url = f"https://d37ci6vzurychx.cloudfront.net/trip-data/{filename}"

output_dir = Path("01-python-sql-ingestion/data")
output_dir.mkdir(parents=True, exist_ok=True)

output_path = output_dir / filename

print(f"Downloading {filename}...")

urllib.request.urlretrieve(url, output_path)

print(f"Download completed: {output_path}")

zones_url = "https://d37ci6vzurychx.cloudfront.net/misc/taxi_zone_lookup.csv"

zones_path = output_dir / "taxi_zone_lookup.csv"

print("Downloading taxi zone lookup CSV...")

urllib.request.urlretrieve(zones_url, zones_path)

print(f"Download completed: {zones_path}")
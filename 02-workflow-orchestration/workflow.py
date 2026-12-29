import subprocess
import sys

from prefect import flow, task


@task(name="Download Taxi Data")
def download_data(year, month, service):
    subprocess.run(
        [
            sys.executable,
            "01-python-sql-ingestion/scripts/download_data.py",
            "--year", str(year),
            "--month", str(month),
            "--service", service,
        ],
        check=True,
    )


@task(name="Load Data into DuckDB")
def load_data(year, month, service):
    subprocess.run(
        [
            sys.executable,
            "01-python-sql-ingestion/scripts/create_database.py",
            "--year", str(year),
            "--month", str(month),
            "--service", service,
        ],
        check=True,
    )


@task(name="Validate Data")
def validate_data():
    subprocess.run(
        [
            sys.executable,
            "01-python-sql-ingestion/scripts/data_quality_checks.py",
        ],
        check=True,
    )



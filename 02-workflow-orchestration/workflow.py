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


@flow(name="NYC Taxi Data Pipeline")
def taxi_pipeline(year=2026, month="01", service="yellow"):
    download_future = download_data.submit(year, month, service)

    load_future = load_data.submit(
        year,
        month,
        service,
        wait_for=[download_future],
    )

    validation_future = validate_data.submit(
        wait_for=[load_future],
    )

    validation_future.result()


if __name__ == "__main__":
    taxi_pipeline()

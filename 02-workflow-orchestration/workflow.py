
import subprocess
import sys
from datetime import date
from zoneinfo import ZoneInfo

from prefect import flow, task
from prefect.runtime import flow_run
from prefect.schedules import Cron


TIMEZONE = ZoneInfo("Asia/Kolkata")



@task(
    name="Download Taxi Data",
    retries=2,
    retry_delay_seconds=10,
)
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


@task(
    name="Load Data into DuckDB",
    retries=2,
    retry_delay_seconds=10,
)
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
def validate_data(year, month, service):
    subprocess.run(
        [
            sys.executable,
            "01-python-sql-ingestion/scripts/data_quality_checks.py",
            "--year", str(year),
            "--month", str(month),
            "--service", service,
        ],
        check=True,
    )



@flow(name="NYC Taxi Data Pipeline")
def taxi_pipeline(
    execution_date: date | None = None,
    service: str = "yellow",
):
    if execution_date is None:
        scheduled_time = flow_run.scheduled_start_time

        if scheduled_time is not None:
            execution_date = scheduled_time.astimezone(TIMEZONE).date()
        else:
            from datetime import datetime
            execution_date = datetime.now(TIMEZONE).date()

    year = execution_date.year
    month = f"{execution_date.month:02d}"

    print(f"Processing {service} taxi data for {year}-{month}")

    download_future = download_data.submit(year, month, service)

    load_future = load_data.submit(
        year,
        month,
        service,
        wait_for=[download_future],
    )

    validation_future = validate_data.submit(
    year,
    month,
    service,
    wait_for=[load_future],
)

    validation_future.result()


if __name__ == "__main__":
    taxi_pipeline.serve(
        name="nyc-taxi-monthly",
        schedule=Cron(
            "0 6 1 * *",
            timezone="Asia/Kolkata",
        ),
    )
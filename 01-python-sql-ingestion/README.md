# Python and SQL Ingestion

A local-first data ingestion foundation built using Python, DuckDB, SQL, and uv.

This module covers file-based ingestion, API ingestion, analytical SQL queries, raw data validation, and reproducible development environments.

## Overview

The module uses two data sources:

1. **NYC Yellow Taxi Trip Data** — Parquet trip records and a CSV zone lookup dataset.
2. **GitHub REST API** — Paginated issue and pull request records from the DataTalksClub Data Engineering Zoomcamp repository.

All ingested data is stored locally in DuckDB.

## Technology Stack

- Python
- DuckDB
- SQL
- Parquet
- CSV
- JSON
- GitHub REST API
- uv
- Git

## Project Structure

```text
01-python-sql-ingestion/
│
├── data/
│   ├── taxi_zone_lookup.csv
│   └── yellow_tripdata_2026-01.parquet
│
├── scripts/
│   ├── download_data.py
│   ├── create_database.py
│   ├── ingest_github_issues.py
│   └── data_quality_checks.py
│
└── README.md
```

The data directory contains local source files and is not committed to Git.

## Data Sources

### 1. NYC Taxi Trip Data

Source: [NYC TLC Trip Record Data](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page)

- Yellow Taxi trip records for January 2026.
- Parquet format.
- Taxi zone lookup CSV.

### 2. GitHub REST API

Source: [DataTalksClub Data Engineering Zoomcamp Repository](https://github.com/DataTalksClub/data-engineering-zoomcamp)

API endpoint:

`https://api.github.com/repos/DataTalksClub/data-engineering-zoomcamp/issues`

The ingestion script retrieves paginated issue and pull request records and stores normalized fields in DuckDB.

## Ingestion Workflow

```text
NYC Taxi Parquet ───────┐
                        │
Taxi Zone CSV ──────────┼──> Python Ingestion ──> DuckDB
                        │
GitHub REST API ────────┘

DuckDB ──> SQL Analysis
       └─> Data Quality Validation
```

## Scripts

| Script                    | Responsibility                                                   |
| ------------------------- | ---------------------------------------------------------------- |
| `download_data.py`        | Downloads NYC Taxi Parquet data and zone lookup CSV.             |
| `create_database.py`      | Loads Parquet and CSV data into DuckDB.                          |
| `ingest_github_issues.py` | Fetches paginated GitHub API records and loads them into DuckDB. |
| `data_quality_checks.py`  | Validates raw tables and reports failed checks.                  |

## Setup

Run commands from the repository root.

Install dependencies:

```bash
uv sync --locked
```

## Running the Pipeline

### 1. Download NYC Taxi Data

```bash
uv run python 01-python-sql-ingestion/scripts/download_data.py
```

Optional parameters:

```bash
uv run python 01-python-sql-ingestion/scripts/download_data.py --service yellow --year 2026 --month 01
```

### 2. Load Data into DuckDB

```bash
uv run python 01-python-sql-ingestion/scripts/create_database.py --service yellow --year 2026 --month 01
```

This creates or replaces the following tables:

- `yellow_taxi_data`
- `taxi_zone_lookup`

Database file: `taxi_rides.duckdb`

### 3. Ingest GitHub API Data

```bash
uv run python 01-python-sql-ingestion/scripts/ingest_github_issues.py
```

This creates or updates the `github_issues` table.

The ingestion supports pagination and repeated loads using the GitHub issue ID as the primary key.

### 4. Run Data Quality Checks

```bash
uv run python 01-python-sql-ingestion/scripts/data_quality_checks.py
```

The validation script checks non-empty tables, required-column nulls, duplicate records and IDs, valid timestamps, and non-negative trip distances.

Critical failures cause the validation process to exit with a non-zero status.

## SQL Concepts Covered

SQL analysis was performed using DuckDB.

Topics included:

- INNER JOIN operations.
- Aggregations using `GROUP BY`.
- Revenue and trip-count analysis.
- Common Table Expressions (CTEs).
- Ranking with `ROW_NUMBER()` and `RANK()`.
- Window functions using `SUM() OVER`.
- Previous-period comparisons using `LAG()`.
- Date-based aggregations.

## Data Quality Findings

Observed results from the January 2026 taxi dataset:

| Metric                              |    Result |
| ----------------------------------- | --------: |
| Total taxi records                  | 3,724,889 |
| Taxi zone records                   |       265 |
| GitHub API records                  |       867 |
| Exact duplicate taxi records        |         0 |
| Duplicate taxi LocationIDs          |         0 |
| Duplicate GitHub issue IDs          |         0 |
| Negative trip distances             |         0 |
| Negative fare records               |    39,463 |
| Negative total amount records       |    39,984 |
| Invalid trip timestamps             |         1 |
| Pickup records outside January 2026 |         7 |

### Null Analysis

The following columns had missing values:

- `passenger_count`
- `RatecodeID`
- `store_and_fwd_flag`
- `congestion_surcharge`
- `Airport_fee`

Each contained 1,088,058 null values (29.21%).

### Validation Observations

- Negative fares and amounts were reported as anomalies rather than automatically deleted.
- One trip had a dropoff timestamp earlier than its pickup timestamp.
- Seven records had pickup timestamps outside January 2026.
- Raw records were retained without modification.

## Reproducibility

Project dependencies are declared in `pyproject.toml` and locked in `uv.lock`.

Use the following commands:

```bash
uv lock --check
uv sync --locked
uv run --locked python --version
```

Local database files, downloaded Parquet datasets, and environment files are excluded through `.gitignore`.

## Key Learnings

- Downloading and ingesting Parquet and CSV datasets.
- Loading structured data into DuckDB.
- Writing analytical SQL queries.
- Fetching paginated REST API data.
- Normalizing nested JSON responses.
- Implementing raw data quality checks.
- Building reproducible Python environments with uv.
- Managing project changes using Git.

---

Part of the [DataTalksClub Data Engineering Zoomcamp](https://github.com/DataTalksClub/data-engineering-zoomcamp).

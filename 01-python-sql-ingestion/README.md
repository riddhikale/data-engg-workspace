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

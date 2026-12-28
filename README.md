# Data Engineering Workspace

A hands-on Data Engineering learning repository following the [DataTalksClub Data Engineering Zoomcamp](https://github.com/DataTalksClub/data-engineering-zoomcamp).

This repository contains practical exercises, implementations, and projects covering data ingestion, processing, orchestration, storage, and analytics.

## Learning Objectives

- Build data ingestion pipelines using Python.
- Work with SQL and analytical databases.
- Understand data quality and validation.
- Manage reproducible Python environments.
- Develop and orchestrate end-to-end data workflows.
- Apply data engineering concepts through practical projects.

## Technology Stack

| Technology           | Purpose                                      |
| -------------------- | -------------------------------------------- |
| Python               | Data ingestion and processing                |
| SQL                  | Data querying and analysis                   |
| DuckDB               | Local analytical database                    |
| Parquet / CSV / JSON | Data formats                                 |
| uv                   | Python dependency and environment management |
| Git / GitHub         | Version control                              |
| PowerShell           | Local development environment                |

## Repository Structure

```text
data-engg-workspace/
│
├── 01-python-sql-ingestion/
│   ├── data/
│   ├── scripts/
│   ├── notebooks/
│   └── README.md
│
├── .gitignore
├── pyproject.toml
├── uv.lock
└── README.md
```

Local datasets, database files, and virtual environments are excluded from version control.

## Modules

### 01. Python and SQL Ingestion

Implemented a local-first data ingestion foundation using Python and DuckDB.

Topics covered:

- NYC Taxi data ingestion.
- SQL joins, aggregations, CTEs, and window functions.
- Paginated REST API ingestion.
- Raw data quality checks.
- Reproducible environments using uv and Git.

[Explore Module 1 →](./01-python-sql-ingestion/README.md)

### Upcoming Modules

Additional modules and projects will be documented here as they are completed.

## Environment Setup

**Prerequisites**

- Python 3.14+
- uv
- Git

Clone the repository:

```bash
git clone https://github.com/riddhikale/data-engg-workspace.git
cd data-engg-workspace
```

Install dependencies:

```bash
uv sync --locked
```

Run Python scripts using:

```bash
uv run python path/to/script.py
```

## Course Reference

- [DataTalksClub Data Engineering Zoomcamp](https://github.com/DataTalksClub/data-engineering-zoomcamp)
- [Course Documentation](https://datatalks.club/blog/data-engineering-zoomcamp.html)

## Author

**Riddhi Kale**

---

This repository is maintained as a practical record of learning and implementing Data Engineering concepts.

import duckdb

print("DuckDB version:", duckdb.__version__)

duckdb.sql("""
    SELECT
        'NYC Taxi' AS dataset,
        COUNT(*) AS total
    FROM range(10)
""").show()
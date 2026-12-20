import duckdb

con = duckdb.connect("taxi_rides.db")


def run_query(title, query):
    print(f"\n{title}")
    result = con.execute(query).fetchall()

    for row in result:
        print(row)


# 1. Check pickup date range
run_query("1. Pickup date range", """
    SELECT
        MIN(tpep_pickup_datetime),
        MAX(tpep_pickup_datetime)
    FROM yellow_taxi_data
""")

# 2. Check invalid passenger counts
run_query("2. Passenger count distribution", """
    SELECT
        passenger_count,
        COUNT(*) AS total_records
    FROM yellow_taxi_data
    GROUP BY passenger_count
    ORDER BY passenger_count
""")


con.close()
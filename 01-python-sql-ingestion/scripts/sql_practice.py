import duckdb

con = duckdb.connect("taxi_rides.db")

def run_query(title, query):
    print(f"\n{title}")
    result = con.execute(query).fetchall()

    for row in result:
        print(row)


# 1. Count trips by payment type
run_query("1. Trips by payment type", """
    SELECT payment_type, COUNT(*) AS total_trips
    FROM yellow_taxi_data
    GROUP BY payment_type
    ORDER BY total_trips DESC
""")

# 2. Average fare by passenger count
run_query("2. Average fare by passenger count", """
    SELECT passenger_count, AVG(fare_amount) AS avg_fare
    FROM yellow_taxi_data
    GROUP BY passenger_count
    ORDER BY passenger_count
""")


con.close()
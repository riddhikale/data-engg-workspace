import duckdb

con = duckdb.connect("taxi_rides.db")

def run_query(title, query):
    print(f"\n{title}")
    results = con.execute(query).fetchall()

    for row in results:
        print(row)



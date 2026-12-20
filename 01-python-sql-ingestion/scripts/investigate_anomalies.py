import duckdb

con = duckdb.connect("taxi_rides.db")

def run_query(title, query):
    print(f"\n{title}")
    print(con.execute(query).fetchall())


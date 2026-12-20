import duckdb

con = duckdb.connect("taxi_rides.db")

print("Available tables:")
print(con.execute("SHOW TABLES").fetchall())

print("\nFirst 5 records:")
con.execute("""
    SELECT *
    FROM yellow_taxi_data
    LIMIT 5
""").show()


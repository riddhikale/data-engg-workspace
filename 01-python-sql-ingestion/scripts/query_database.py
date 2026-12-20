import duckdb

con = duckdb.connect("taxi_rides.db")

print("Available tables:")
print(con.execute("SHOW TABLES").fetchall())

print("\nFirst 5 records:")
result = con.execute("""
    SELECT *
    FROM yellow_taxi_data
    LIMIT 5
""").fetchall()

print(result)

#calculate average trip distance
print("\nAverage trip distance:")
result = con.execute("""
    SELECT AVG(trip_distance)
    FROM yellow_taxi_data
""").fetchone()

print(result[0])

con.close()
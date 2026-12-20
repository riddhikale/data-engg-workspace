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

#calculate average trip distance
print("\nAverage trip distance:")
con.execute("""
    SELECT AVG(trip_distance)
    FROM yellow_taxi_data
""").show()

con.close()
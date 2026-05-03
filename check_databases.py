import mysql.connector

conn = mysql.connector.connect(
    host="87.110.123.151",
    port=3306,
    user="fita",
    password="2026-04-28"
)

cursor = conn.cursor()
cursor.execute("SHOW DATABASES")

print("Pieejamās datubāzes:")
for db in cursor.fetchall():
    print(" -", db[0])

cursor.close()
conn.close()
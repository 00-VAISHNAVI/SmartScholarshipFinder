import sqlite3

conn = sqlite3.connect("database/database.db")
cur = conn.cursor()

cur.execute("SELECT * FROM users")
rows = cur.fetchall()

print("Users in database:")

for row in rows:
    print(row)

conn.close()
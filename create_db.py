import sqlite3
import os

# Create database folder if not exists
os.makedirs("database", exist_ok=True)

conn = sqlite3.connect("database/database.db")
cur = conn.cursor()

# ---------------- USERS TABLE ----------------
cur.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    password TEXT NOT NULL
)
""")

# ---------------- PROFILES TABLE ----------------
cur.execute("""
CREATE TABLE IF NOT EXISTS profiles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    cgpa REAL DEFAULT 0,
    income REAL DEFAULT 0
)
""")

# ---------------- APPLICATIONS TABLE ----------------
cur.execute("""
CREATE TABLE IF NOT EXISTS applications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    scholarship_name TEXT NOT NULL,
    amount REAL NOT NULL
)
""")

conn.commit()
conn.close()

print("✅ Database + Tables Created Successfully")
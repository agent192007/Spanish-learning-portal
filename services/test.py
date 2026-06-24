import sqlite3
import os

DB_FILE = "vocabulary.db"

print("Current directory:", os.getcwd())
print("Database path:", os.path.abspath(DB_FILE))
print("Database exists:", os.path.exists(DB_FILE))

conn = sqlite3.connect(DB_FILE)
cur = conn.cursor()

cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
print("Tables:", cur.fetchall())
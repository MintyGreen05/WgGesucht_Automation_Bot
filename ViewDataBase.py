import sqlite3
import json

db_path = "results.db"  # path to your DB file
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# List all tables
cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
tables = cursor.fetchall()
print("Tables:", tables)

# Show all rows in the 'results' table
cursor.execute("SELECT * FROM results")
rows = cursor.fetchall()

for row in rows:
    print({
        "id": row[0],
        "description": row[1],
        "fit": bool(row[2]),
        "score": row[3],
        "reasons": json.loads(row[4]),
        "message": row[5],
        "timestamp": row[6] if len(row) > 6 else None
    })

conn.close()

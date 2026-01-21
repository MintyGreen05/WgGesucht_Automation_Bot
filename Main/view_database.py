import sqlite3
import json

db_path = "../results.db"  # path to your DB file
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# List all tables
cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
tables = cursor.fetchall()

# Show all rows in the 'results' table
cursor.execute("SELECT * FROM results")
rows = cursor.fetchall()

for row in rows:
    print("id:", row[0])
    print("description:", str(row[1]).replace("\\n", "\n").replace("\\r", "\r"))
    print("fit:", bool(row[2]))
    print("score:", row[3])
    print("reasons:", json.loads(row[4]))
    print("message:", row[5])
    print("message_sent:", row[6])
    print("timestamp:", row[7])

    print("-" * 80)  # separator between rows

conn.close()

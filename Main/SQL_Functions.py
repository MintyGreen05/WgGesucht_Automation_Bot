import sqlite3
from typing import Any
import json

def save_result_db(db_path: str, row: dict[str, Any]):
    conn = sqlite3.connect(db_path)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS results (
            id TEXT PRIMARY KEY,
            item TEXT,
            fit INTEGER,
            score REAL,
            reasons TEXT,
            message TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    c.execute("""
        INSERT OR REPLACE INTO results (id, item, fit, score, reasons, message)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        row["id"],
        row["item"],
        int(row["fit"]),
        row["score"],
        json.dumps(row["reasons"]),
        row.get("message")
    ))
    conn.commit()
    conn.close()


def is_listing_in_db(db_path: str, lid: str) -> bool:
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    # use the same table 'results' here
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS results (
            id TEXT PRIMARY KEY,
            item TEXT,
            fit INTEGER,
            score REAL,
            reasons TEXT,
            message TEXT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    cursor.execute("SELECT 1 FROM results WHERE id = ?", (lid,))
    exists = cursor.fetchone() is not None
    conn.close()
    return exists

def get_listing_message(db_path, lid):
    """
    Retrieve the message for a given listing ID from the database.
    Returns the message string if found, otherwise None.
    """
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Replace 'listings' with your actual table name and 'message' with the column name
        cursor.execute("SELECT message FROM results WHERE id = ?", (lid,))
        result = cursor.fetchone()  # Returns a tuple like (message,) or None
        
        if result:
            return result[0]  # The message
        else:
            return None
    finally:
        conn.close()

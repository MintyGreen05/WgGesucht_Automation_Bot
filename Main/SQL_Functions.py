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
            message_sent INTEGER,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    c.execute("""
        INSERT OR REPLACE INTO results (id, item, fit, score, reasons, message, message_sent)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        row["id"],
        row["item"],
        int(row["fit"]),
        row["score"],
        json.dumps(row["reasons"]),
        row.get("message"),
        row.get("message_sent")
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
            message_sent INTEGER,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    """)
    cursor.execute("SELECT 1 FROM results WHERE id = ?", (lid,))
    exists = cursor.fetchone() is not None
    conn.close()
    return exists


def get_listing_message(db_path, lid):
    """
    Returns True if message_sent == 1 for this listing ID,
    otherwise returns False.
    """
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        cursor.execute(
            "SELECT message_sent FROM results WHERE id = ?",
            (lid,)
        )
        result = cursor.fetchone()

        return bool(result[0]) if result is not None else False

    finally:
        conn.close()

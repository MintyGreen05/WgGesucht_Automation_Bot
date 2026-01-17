import os
import json
from typing import List, Dict, Any

PROCESSED_FILE = os.environ.get("PROCESSED_FILE", "processed_listings.json")

def load_processed() -> List[Dict[str, Any]]:
    if os.path.exists(PROCESSED_FILE):
        with open(PROCESSED_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

def save_processed(data: List[Dict[str, Any]]):
    with open(PROCESSED_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def is_processed(listing_id: str, processed: List[Dict[str, Any]]) -> bool:
    return any(item.get("id") == listing_id for item in processed)

def upsert_processed(record: Dict[str, Any], processed: List[Dict[str, Any]]):
    for i, item in enumerate(processed):
        if item.get("id") == record["id"]:
            processed[i] = record
            break
    else:
        processed.append(record)
    save_processed(processed)
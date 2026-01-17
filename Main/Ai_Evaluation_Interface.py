
import json
from typing import Any
import logging
import re
from pathlib import Path
from Ai_Client import call_ai

REQ_FILE = Path("../requirements.json")
requirements = json.loads(REQ_FILE.read_text(encoding="utf-8"))

# Example: make a string representation of apartment_preferences without language
requirements_str = ", ".join(
    f"{k}={v}" 
    for k, v in requirements[0].items()
)
def safe_parse_json(raw: str) -> dict[str, Any]:
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        m = re.search(r"\{.*\}", raw, re.S)
        if m:
            return json.loads(m.group(0))
        raise
def call_Evaluation_ai(description: str, type: str) -> dict[str, Any]:
    # Use f-string to inject requirements_str into the system message
    SYSTEM_EVAL = f"""You are a strict JSON-output evaluator for {type} listings.
    Your task is to check if a listing meets the following requirements:
    {requirements_str}

    OUTPUT RULES:
    - Respond ONLY in JSON. No explanations, no extra text.
    - JSON must have exactly these keys:
        - "fit": boolean (true if listing meets all requirements, false otherwise)
        - "score": number (0-100, indicating how well it meets the requirements)
        - "reasons": array of strings explaining why it passes or fails for each requirement given

    EXAMPLE RESPONSE:
    {{
    "fit": true,
    "score": 90,
    "reasons": ["Rent is within limit", "City is correct", "Move-in date is acceptable", "Pets not allowed"]
    }}

    Process the input and respond ONLY in this JSON format."""

    messages = [
        SYSTEM_EVAL,
        description,
    ]
    raw = call_ai(messages,500,0.1,2,1.0)

    try:
        parsed = safe_parse_json(raw)
    except Exception:
        logging.exception("Failed to parse AI eval JSON; raw output below")
        logging.info("RAW AI EVAL: %s", raw)
        return {"fit": False, "score": 0, "reasons": ["parse_error"], "raw": raw}

    return {
        "fit": bool(parsed.get("fit")),
        "score": float(parsed.get("score", 0)),
        "reasons": parsed.get("reasons", []) or [],
        "raw": raw,
    }
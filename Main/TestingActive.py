
import json
from pathlib import Path
from Ai_Client import call_ai

from pathlib import Path
import json

REQ_FILE = Path("../requirements.json")
requirements = json.loads(REQ_FILE.read_text(encoding="utf-8"))

# Make a string representation of the rules
requirements_str = ", ".join(f"{k}={v}" for k, v in requirements.items() if k != "language")
type = "apartment"

# Use f-string to inject requirements_str into the system message
SYSTEM_EVAL = f"""You are a strict JSON-output evaluator for {type} listings.
Your task is to check if a listing meets the following requirements:
{requirements_str}

OUTPUT RULES:
- Respond ONLY in JSON. No explanations, no extra text.
- JSON must have exactly these keys:
    - "fit": boolean (true if listing meets all requirements, false otherwise)
    - "score": number (0-100, indicating how well it meets the requirements)
    - "reasons": array of short strings explaining why it passes or fails

EXAMPLE RESPONSE:
{{
  "fit": true,
  "score": 90,
  "reasons": ["Rent is within limit", "City is correct", "Move-in date is acceptable", "Pets not allowed"]
}}

Process the input and respond ONLY in this JSON format."""

payload = {"description": "apartment in berlin, noisy, 500 euro monthly", "requirements": "apartment is in berlin in berlin, maximum rent can be is 600 euro montly"}
test_messages = [
    SYSTEM_EVAL,
    json.dumps(payload, ensure_ascii=False),
]
print(call_ai(test_messages,500,0.5,2,1.0))
import json
from pathlib import Path
MES_FILE = Path("../message_guide.json")
m = json.loads(MES_FILE.read_text(encoding="utf-8"))

message_guide = "\n".join(
    f"{k}: {v}" for k, v in m.items()
)


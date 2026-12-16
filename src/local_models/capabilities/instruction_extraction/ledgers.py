"""Reading the JSON-lines ledgers and evaluation files this capability's modules share."""

import json
from pathlib import Path


def read_jsonl(path) -> list:
    """Every JSON object in a JSON-lines file, skipping blank lines; the file is closed after."""
    return [
        json.loads(line)
        for line in Path(path).read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]

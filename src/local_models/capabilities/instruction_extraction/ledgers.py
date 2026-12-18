"""Reading the JSON-lines ledgers and evaluation files this capability's modules share."""

import json
from pathlib import Path


def read_jsonl(path) -> list:
    """Every JSON object in a JSON-lines file, skipping blank lines; the file is closed after."""
    return [
        json.loads(line)
        # split("\n"), not splitlines(): splitlines() also breaks at U+2028, U+2029 and U+0085,
        # which message text can contain inside one JSON row.
        for line in Path(path).read_text(encoding="utf-8").split("\n")
        if line.strip()
    ]


def failed_call(row) -> bool:
    """A row whose model call failed: not a judgment, and judged again on resume."""
    return (row.get("abstain_reason") or "").startswith("model call failed")


def one_per_sample(rows) -> list:
    """One row per sample: its last non-failed row, or its last row when every call failed.

    judge_items appends a retried row beside the stale failed row, and a ledger exported twice
    holds the same judgment twice; the last row per sample is the judge's final answer.
    """
    latest = {}
    for row in rows:
        digest = row["sample"]["sha256"]
        if failed_call(row) and digest in latest and not failed_call(latest[digest]):
            continue
        latest[digest] = row
    return list(latest.values())

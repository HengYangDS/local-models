"""The shared evaluation corpora under `fixtures/`, one JSON file each.

Measurement scripts import this module in their runtimes' own interpreters, so it stays standard
library only and parseable by Python 3.11. JSON has no tuples: a pair comes back as a list.
"""

import json

from local_models.core.paths import FIXTURES


def load(name: str) -> dict:
    """The fixture `fixtures/<name>.json`."""
    return json.loads((FIXTURES / f"{name}.json").read_text(encoding="utf-8"))

"""Evaluation inputs that are data: corpora, labelled items and prompts, read from `fixtures/`.

Each fixture is one JSON file, so its language and content are data and the code holds none.
Tuples come back as lists; a caller that needs tuples converts where it uses them.
"""

import hashlib
import json

from local_models.core.paths import FIXTURES


def load(name: str) -> dict:
    """The fixture `fixtures/<name>.json`."""
    return json.loads((FIXTURES / f"{name}.json").read_text(encoding="utf-8"))


def digest(name: str) -> str:
    """The SHA-256 of a fixture file, recorded with every result that used it."""
    return hashlib.sha256((FIXTURES / f"{name}.json").read_bytes()).hexdigest()

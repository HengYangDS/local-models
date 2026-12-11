"""Where this repository and its build tree are, resolved from this file.

Every bench script imports its paths from here, so the repository can move without an edit.
`EVIDENCE` holds each run's inputs and outputs, named by the capability that produced them;
`MODELS` holds weights that were downloaded outside a package manager's own store.
"""

from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
BENCH = REPO / "bench"
BUILD = REPO / "build"
EVIDENCE = BUILD / "evidence"
MODELS = BUILD / "runtime" / "models"
LOOSE = EVIDENCE / "loose"


def evidence(name: str) -> str:
    """The evidence directory of one capability, as a string for the scripts' f-strings."""
    return str(EVIDENCE / name)

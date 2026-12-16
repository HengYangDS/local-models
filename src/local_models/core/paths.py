"""Where the repository, its build tree and the shared tool cache are.

Every path is derived from the repository root, which is found from this file, so the checkout can
move without an edit. Two environment variables override the places outside the checkout.
"""

import os
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
BUILD = REPO / "build"
EVIDENCE = BUILD / "evidence"
MODELS = BUILD / "runtime" / "models"
WORK = BUILD / "runtime" / "work"
CATALOG = REPO / "catalog"
FIXTURES = REPO / "fixtures"


def evidence(name: str) -> Path:
    """The evidence directory of one evaluation."""
    return EVIDENCE / name


def tool_cache(name: str) -> Path:
    """One directory of the film toolchain's model cache, read in place.

    `ETHOS_TOOL_CACHE` moves the whole cache; its default is the ethos-film checkout's own.
    """
    default = Path.home() / "projects" / "ethos-film" / "build" / "runtime" / "tool-cache"
    return Path(os.environ.get("ETHOS_TOOL_CACHE", default)) / name

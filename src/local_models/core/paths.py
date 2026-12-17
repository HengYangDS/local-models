"""Where the repository, its build tree, the capability scripts and the shared tool cache are.

Every path is derived from the repository root, which is found from this file, so the checkout can
move without an edit. Measurement scripts import this module in their runtimes' own interpreters, so
it stays standard library only and parseable by Python 3.11. `evidence`, `models`, `tool_cache` and
`scripts` return strings, because the scripts join them into longer paths.
"""

import os
import re
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
BUILD = REPO / "build"
EVIDENCE = BUILD / "evidence"
# Single inputs that several runs share, such as the OCR test page and the vision test image.
LOOSE = EVIDENCE / "loose"
MODELS = BUILD / "runtime" / "models"
WORK = BUILD / "runtime" / "work"
CATALOG = REPO / "catalog"
FIXTURES = REPO / "fixtures"
CAPABILITIES = Path(__file__).resolve().parents[1] / "capabilities"


def evidence(name: str) -> str:
    """The evidence directory of one evaluation."""
    return str(EVIDENCE / name)


def models(name: str) -> str:
    """The weights directory one downloaded package or family lives in."""
    return str(MODELS / name)


def tool_cache(name: str) -> str:
    """One directory of the film toolchain's model cache, read in place.

    `ETHOS_TOOL_CACHE` moves the whole cache; its default is the ethos-film checkout's own.
    """
    default = Path.home() / "projects" / "ethos-film" / "build" / "runtime" / "tool-cache"
    return str(Path(os.environ.get("ETHOS_TOOL_CACHE", default)) / name)


def scripts(capability: str) -> str:
    """The measurement scripts of one capability, named as in the catalog."""
    return str(CAPABILITIES / capability.replace("-", "_") / "scripts")


def derived(source: str, pattern: str, replacement: str) -> str:
    """A sibling output path: `source` with `pattern` replaced by `replacement`.

    Refuses when the name does not change, because the output would be the input the caller read.
    """
    out = re.sub(pattern, replacement, source)
    if out == source:
        raise SystemExit(f"{source}: {pattern!r} changes nothing; refusing to overwrite the input")
    return out

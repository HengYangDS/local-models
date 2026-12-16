"""Per-file identity of downloaded weights: recorded size and SHA-256, recomputed on demand.

A record is a TSV under `catalog/weights/<package>.tsv`, one line per file: the path relative to
`build/`, the size in bytes, and the SHA-256. Hugging Face's own `.cache/` metadata beside the
files is not part of a package and is neither recorded nor reported.
"""

import hashlib
from dataclasses import dataclass
from pathlib import Path

from local_models.core.paths import BUILD


@dataclass(frozen=True)
class Entry:
    path: str
    size: int
    sha256: str


def read(record: Path) -> list[Entry]:
    entries = []
    for number, line in enumerate(record.read_text(encoding="utf-8").splitlines(), 1):
        parts = line.split("\t")
        if len(parts) != 3 or not parts[1].isdigit() or len(parts[2]) != 64:
            raise ValueError(f"{record.name}:{number}: expected path, size and sha256")
        entries.append(Entry(parts[0], int(parts[1]), parts[2]))
    if not entries:
        raise ValueError(f"{record.name}: empty")
    return entries


def sha256(path: Path, chunk: int = 1 << 24) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        while block := handle.read(chunk):
            digest.update(block)
    return digest.hexdigest()


def differences(record: Path, root: Path = BUILD) -> list[str]:
    """Each recorded file that is missing or differs in size or hash, one line each; [] if none."""
    found = []
    for entry in read(record):
        path = root / entry.path
        if not path.is_file():
            found.append(f"missing {entry.path}")
            continue
        size = path.stat().st_size
        if size != entry.size:
            found.append(f"size {entry.path}: recorded {entry.size}, found {size}")
            continue
        digest = sha256(path)
        if digest != entry.sha256:
            found.append(f"sha256 {entry.path}: recorded {entry.sha256}, found {digest}")
    return found

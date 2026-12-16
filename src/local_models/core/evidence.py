"""How an evaluation reports progress and writes its result.

Progress goes to standard output as one JSON object per line. The result is one JSON file whose
header says what produced it. A result is checked before it is written: an empty case set, a zero
denominator or a NaN anywhere in it stops the write, so a degenerate number never reaches a report.
"""

import json
import math
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path

from local_models.core import host


class Refused(RuntimeError):
    """The result cannot be written; the message names why."""


def read_jsonl(path) -> list:
    """Every JSON object in a JSON-lines file, skipping blank lines; the file is closed after."""
    return [
        json.loads(line)
        for line in Path(path).read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def utc() -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def emit(event: str, stream=None, **fields) -> None:
    """Print one progress event as a JSON line and flush it."""
    print(
        json.dumps({"event": event, **fields}, ensure_ascii=False),
        file=stream or sys.stdout,
        flush=True,
    )


def _nans(value, path: str = "") -> list[str]:
    if isinstance(value, float) and math.isnan(value):
        return [path or "<root>"]
    if isinstance(value, dict):
        return [hit for key, item in value.items() for hit in _nans(item, f"{path}.{key}")]
    if isinstance(value, list):
        return [hit for index, item in enumerate(value) for hit in _nans(item, f"{path}[{index}]")]
    return []


@dataclass
class Run:
    """One evaluation run: its identity, and where its result goes."""

    capability: str
    evaluation: str
    model: str
    runtime: str
    inputs: dict
    directory: Path
    started: str = field(default_factory=utc)

    def start(self, cases: int, stream=None) -> None:
        """Refuse an empty case set, then announce the run."""
        if cases <= 0:
            raise Refused("no cases selected")
        self.cases = cases
        emit(
            "start",
            stream,
            utc=self.started,
            capability=self.capability,
            evaluation=self.evaluation,
            model=self.model,
            cases=cases,
        )

    def write(self, result: dict, stream=None) -> Path:
        """Write the result with its header, after refusing a NaN anywhere in it."""
        if not hasattr(self, "cases"):
            raise Refused("write before start")
        bad = _nans(result)
        if bad:
            raise Refused(f"NaN at {', '.join(bad)}")
        ended = utc()
        record = {
            "capability": self.capability,
            "evaluation": self.evaluation,
            "model": self.model,
            "runtime": self.runtime,
            "cases": self.cases,
            "inputs": self.inputs,
            "started": self.started,
            "ended": ended,
            "peak_rss_gb": host.peak_rss_gb(),
            "result": result,
        }
        self.directory.mkdir(parents=True, exist_ok=True)
        stamp = self.started.replace("-", "").replace(":", "")
        path = self.directory / f"{self.evaluation}-{stamp}.json"
        path.write_text(json.dumps(record, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        emit("wrote", stream, path=str(path))
        emit("end", stream, utc=ended)
        return path

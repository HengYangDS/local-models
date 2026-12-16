"""Read the value a consumer pins, from the file and key its catalog entry names.

A key is dotted. A segment that names a string holding JSON is decoded before the next segment is
read, which is how a launchd plist carries a JSON request body in one environment variable.
Supported files: property lists (`.plist`), JSON, TOML, and Python source, where the first segment
names a module-level constant whose value is a literal.
"""

import ast
import json
import plistlib
import tomllib
from pathlib import Path

from local_models.core.paths import REPO


class Unreadable(ValueError):
    """The file or key could not be read; the message names which."""


def _load(path: Path):
    if not path.is_file():
        raise Unreadable(f"{path}: missing")
    data = path.read_bytes()
    try:
        if path.suffix == ".py":
            return _constants(data.decode("utf-8"))
        if path.suffix == ".plist":
            return plistlib.loads(data)
        if path.suffix == ".toml":
            return tomllib.loads(data.decode("utf-8"))
        return json.loads(data)
    except (ValueError, SyntaxError, plistlib.InvalidFileException) as error:
        raise Unreadable(f"{path}: {error}") from error


def _constants(source: str) -> dict:
    """Module-level `NAME = <literal>` assignments of a Python source file."""
    found = {}
    for node in ast.parse(source).body:
        if isinstance(node, ast.Assign | ast.AnnAssign):
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            try:
                value = ast.literal_eval(node.value)
            except ValueError:
                continue
            for target in targets:
                if isinstance(target, ast.Name):
                    found[target.id] = value
    return found


def read(file: str, key: str):
    """The value at the dotted key, or Unreadable naming the file and the missing segment.

    A relative file is taken from the repository root, as the catalog's other paths are.
    """
    value = _load(REPO / Path(file).expanduser())
    for segment in key.split("."):
        if isinstance(value, str):
            try:
                value = json.loads(value)
            except ValueError as error:
                raise Unreadable(
                    f"{file}: {segment!r} is inside a string that is not JSON"
                ) from error
        if not isinstance(value, dict) or segment not in value:
            raise Unreadable(f"{file}: no key {key!r} (stopped at {segment!r})")
        value = value[segment]
    return value

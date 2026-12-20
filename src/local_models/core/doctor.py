"""Compare this host with the catalog, read-only.

Each check returns findings, one line each, naming the catalog key it concerns. Nothing here writes,
loads or unloads; the only network calls are to the declared servers' version and status endpoints.
"""

import json
import subprocess
from collections import defaultdict
from collections.abc import Callable
from pathlib import Path

from local_models.core import catalog as catalog_module
from local_models.core import pins, weights


class Unreachable(RuntimeError):
    """A declared server did not answer its version request."""


def _server_version(url: str, opener) -> str:
    request_url = f"{url}/api/version"
    try:
        with opener(request_url, timeout=3) as response:
            return json.loads(response.read().decode("utf-8")).get("version", "")
    except (OSError, ValueError) as error:
        raise Unreachable(f"{request_url}: {error}") from error


def _package_version(python: list[str], package: str, module: str = "", run=subprocess.run) -> str:
    """The installed version of `package`, or "" when it is absent or `module` does not import.

    Metadata alone survives a broken install (an editable package whose source moved), so the
    module the scripts import is located too.
    """
    probe = f"import importlib.metadata as m; print(m.version({package!r}))"
    if module:
        probe = f"import importlib.util as u; assert u.find_spec({module!r}); {probe}"
    try:
        done = run(
            [*python, "-I", "-c", probe], capture_output=True, text=True, timeout=30, check=False
        )
    except OSError, subprocess.TimeoutExpired:
        return ""
    return done.stdout.strip() if done.returncode == 0 else ""


def runtimes(c: catalog_module.Catalog, opener, run=subprocess.run) -> list[str]:
    """Each runtime that is absent or at another version than declared."""
    found = []
    for runtime in c.runtimes.values():
        where = f"runtimes.{runtime.name}"
        if runtime.kind == "server":
            try:
                observed = _server_version(runtime.location, opener)
            except Unreachable as error:
                found.append(f"{where}: not reachable ({error})")
                continue
        else:
            path = runtime.path()
            if not path.exists():
                found.append(f"{where}: {path} does not exist")
                continue
            if not runtime.version:
                continue
            observed = (
                _package_version(runtime.python(), runtime.package, runtime.module, run)
                if runtime.package
                else ""
            )
        if runtime.version and observed != runtime.version:
            found.append(f"{where}: declared {runtime.version}, found {observed or 'nothing'}")
    return found


def consumers(c: catalog_module.Catalog, read: Callable = pins.read) -> list[str]:
    """Each pin that differs from its capability's models, and each setting at variance with its
    runtime's declared value or, when it declares none, with another caller's."""
    found = []
    for consumer in c.consumers.values():
        for pin in consumer.pins:
            where = f"consumers.{consumer.name} ({pin.file} {pin.key})"
            try:
                value = read(pin.file, pin.key)
            except pins.Unreadable as error:
                found.append(f"{where}: {error}")
                continue
            if isinstance(value, str) and pin.strip and value.startswith(pin.strip):
                value = value[len(pin.strip) :]
            capability = c.capability(pin.capability)
            allowed = {c.models[m].id for m in capability.chosen + capability.alternatives}
            if value not in allowed:
                found.append(
                    f"{where}: pins {value!r}, not one of {sorted(allowed)} for {capability.name}"
                )
    for consumer in c.consumers.values():
        for pin in consumer.runs:
            where = f"consumers.{consumer.name} ({pin.file} {pin.key})"
            try:
                value = read(pin.file, pin.key)
            except pins.Unreadable as error:
                found.append(f"{where}: {error}")
                continue
            found.extend(f"{where}: {line}" for line in _run_differences(value, pin.script))
    values: dict[tuple[str, str], list[tuple[str, str, object]]] = defaultdict(list)
    declared: set[tuple[str, str]] = set()
    for consumer in c.consumers.values():
        for pin in consumer.settings:
            declared.add((pin.runtime, pin.setting))
            try:
                value = read(pin.file, pin.key)
            except pins.Unreadable as error:
                found.append(f"consumers.{consumer.name} ({pin.file} {pin.key}): {error}")
                continue
            values[(pin.runtime, pin.setting)].append((consumer.name, pin.key, value))
    for runtime in c.runtimes.values():
        if runtime.keep_alive is None:
            continue
        sent = values.pop((runtime.name, "keep_alive"), [])
        if (runtime.name, "keep_alive") not in declared:
            found.append(
                f"runtimes.{runtime.name}: no consumer declares keep_alive, "
                f"declared {runtime.keep_alive!r}"
            )
        wrong = [(name, key, value) for name, key, value in sent if value != runtime.keep_alive]
        if wrong:
            listed = ", ".join(f"{name} ({key})={value!r}" for name, key, value in wrong)
            found.append(
                f"runtimes.{runtime.name}: callers send keep_alive other than the declared "
                f"{runtime.keep_alive!r}: {listed}"
            )
    for (runtime, setting), sent in sorted(values.items()):
        if len({json.dumps(value, sort_keys=True) for _, _, value in sent}) > 1:
            listed = ", ".join(f"{name}={value!r}" for name, _, value in sent)
            found.append(f"runtimes.{runtime}: callers send different {setting}: {listed}")
    return found


def _run_differences(value, script: str) -> list[str]:
    """Whether a consumer's command line names an existing copy of this repository's `script`.

    Any checkout of the repository counts, so a work lane does not report the canonical one.
    """
    words = value if isinstance(value, list) else [value]
    named = [str(w) for w in words if isinstance(w, str) and w.endswith(f"/{script}")]
    if not named:
        return [f"runs {value!r}, not this repository's {script}"]
    return [f"{path} does not exist" for path in named if not Path(path).expanduser().is_file()]


def weight_records(c: catalog_module.Catalog, root: Path | None = None) -> list[str]:
    """Each recorded weight file that is missing or changed (reads every byte)."""
    found = []
    for package, record in c.weights.items():
        lines = weights.differences(record, root) if root else weights.differences(record)
        found.extend(f"weights.{package}: {line}" for line in lines)
    return found

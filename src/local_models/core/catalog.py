"""The declared facts under `catalog/`, loaded and checked as one consistent set.

Five files, one kind of fact each: capabilities, models, runtimes, consumers, and the per-file
identity of downloaded weights (`weights/<package>.tsv`). Every reference between them is checked
when they load, so a command never acts on a catalog that names something it does not declare.
"""

import os
import tomllib
from dataclasses import dataclass
from pathlib import Path

from local_models.core.paths import CATALOG, REPO


class Invalid(ValueError):
    """The catalog is inconsistent; the message names the file, the key and the field."""


@dataclass(frozen=True)
class Runtime:
    """How a model is reached: a running server, an interpreter holding its library, or a command.

    `version` is checked by `doctor`: the server's reported version, or for an interpreter the
    installed version of `package`, counted only when `module`, the import the scripts use, loads.
    """

    name: str
    kind: str  # "server", "interpreter" or "command"
    location: str  # URL for a server; otherwise a path, "~"-expanded, relative to the repository
    version: str = ""
    package: str = ""
    module: str = ""
    shared: bool = False
    # For a shared server: the keep_alive every declared caller must send; checked by `doctor`.
    keep_alive: str | None = None
    # For an interpreter started through another program, such as uvx: the arguments after it.
    args: tuple[str, ...] = ()

    def path(self) -> Path:
        """The location as an absolute path; a relative one is taken from the repository root."""
        return REPO / Path(self.location).expanduser()

    def python(self) -> list[str]:
        """The command that starts this interpreter's Python."""
        return [str(self.path()), *self.args]


@dataclass(frozen=True)
class Model:
    """One model. `id` is the name its runtime and its consumers use for it."""

    name: str
    id: str
    runtime: str
    source: str
    revision: str = ""
    licence: str = ""
    weights: str = ""  # a package under catalog/weights/, when this repository downloaded it

    def snapshot(self) -> Path:
        """The Hugging Face cache snapshot of the revision the catalog pins.

        `HF_HUB_CACHE` moves the cache, as huggingface_hub reads it.
        """
        if not self.revision:
            raise Invalid(f"models.toml: [{self.name}] declares no revision to pin a snapshot to")
        hub = Path(os.environ.get("HF_HUB_CACHE") or Path.home() / ".cache" / "huggingface" / "hub")
        return hub / f"models--{self.id.replace('/', '--')}" / "snapshots" / self.revision


@dataclass(frozen=True)
class Capability:
    """A job a model does. `alternatives` are other models a consumer may pin; the page says which
    of them are measured."""

    name: str
    effect: str
    status: str  # "chosen", "untested" or "omitted"
    chosen: tuple[str, ...] = ()
    alternatives: tuple[str, ...] = ()
    reason: str = ""


@dataclass(frozen=True)
class Pin:
    """Where a consumer names a value: a file and a dotted key inside it.

    A model pin names the capability it serves; a setting pin names the shared runtime and the
    setting; a run names `script`, the repository file the consumer starts by path. `strip`
    removes a prefix the consumer adds, such as "ollama/".
    """

    file: str
    key: str
    capability: str = ""
    runtime: str = ""
    setting: str = ""
    script: str = ""
    strip: str = ""


@dataclass(frozen=True)
class Consumer:
    name: str
    uses: tuple[str, ...]
    pins: tuple[Pin, ...] = ()
    settings: tuple[Pin, ...] = ()
    runs: tuple[Pin, ...] = ()


@dataclass(frozen=True)
class Catalog:
    capabilities: dict[str, Capability]
    models: dict[str, Model]
    runtimes: dict[str, Runtime]
    consumers: dict[str, Consumer]
    weights: dict[str, Path]

    def capability(self, name: str) -> Capability:
        if name not in self.capabilities:
            raise Invalid(f"capabilities.toml: no capability {name!r}")
        return self.capabilities[name]


STATUSES = ("chosen", "untested", "omitted")
RUNTIME_KINDS = ("server", "interpreter", "command")


def _read(root: Path, name: str) -> dict[str, dict]:
    """The file's top-level tables, one per entry; any other top-level value is refused."""
    path = root / name
    try:
        data = tomllib.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as error:
        raise Invalid(f"{name}: missing") from error
    except tomllib.TOMLDecodeError as error:
        raise Invalid(f"{name}: {error}") from error
    for key, entry in data.items():
        if not isinstance(entry, dict):
            raise Invalid(f"{name}: {key!r} is not a table")
    return data


def _build(cls, file: str, key: str, entry: dict, **extra):
    fields = {name: entry[name] for name in entry}
    try:
        return cls(name=key, **{**fields, **extra})
    except TypeError as error:
        raise Invalid(f"{file}: [{key}] {error}") from error


def load(root: Path = CATALOG) -> Catalog:
    """Load and cross-check the whole catalog; raise Invalid naming the first inconsistency."""
    runtimes = {}
    for key, entry in _read(root, "runtimes.toml").items():
        args = tuple(entry.pop("args", ()))
        runtimes[key] = _build(Runtime, "runtimes.toml", key, entry, args=args)
    models = {
        key: _build(Model, "models.toml", key, entry)
        for key, entry in _read(root, "models.toml").items()
    }
    capabilities = {}
    for key, entry in _read(root, "capabilities.toml").items():
        tuples = {name: tuple(entry.pop(name, ())) for name in ("chosen", "alternatives")}
        capabilities[key] = _build(Capability, "capabilities.toml", key, entry, **tuples)
    consumers = {}
    for key, entry in _read(root, "consumers.toml").items():
        try:
            pins = {
                name: tuple(Pin(**pin) for pin in entry.pop(name, ()))
                for name in ("pins", "settings", "runs")
            }
        except TypeError as error:
            raise Invalid(f"consumers.toml: [{key}] {error}") from error
        uses = tuple(entry.pop("uses", ()))
        consumers[key] = _build(Consumer, "consumers.toml", key, entry, uses=uses, **pins)
    weights = {path.stem: path for path in sorted((root / "weights").glob("*.tsv"))}
    catalog = Catalog(capabilities, models, runtimes, consumers, weights)
    _check(catalog)
    return catalog


def _check(catalog: Catalog) -> None:
    for runtime in catalog.runtimes.values():
        if runtime.kind not in RUNTIME_KINDS:
            raise Invalid(f"runtimes.toml: [{runtime.name}] kind {runtime.kind!r}")
        if runtime.keep_alive is not None:
            if not isinstance(runtime.keep_alive, str) or not runtime.keep_alive:
                raise Invalid(
                    f"runtimes.toml: [{runtime.name}] keep_alive must be a non-empty string"
                )
            if not runtime.shared:
                raise Invalid(f"runtimes.toml: [{runtime.name}] keep_alive needs shared = true")
            if runtime.kind != "server":
                raise Invalid(f"runtimes.toml: [{runtime.name}] keep_alive needs a server runtime")
    for model in catalog.models.values():
        if model.runtime not in catalog.runtimes:
            raise Invalid(f"models.toml: [{model.name}] runtime {model.runtime!r} is not declared")
        if model.weights and model.weights not in catalog.weights:
            raise Invalid(f"models.toml: [{model.name}] weights {model.weights!r} has no record")
    for capability in catalog.capabilities.values():
        if capability.status not in STATUSES:
            raise Invalid(f"capabilities.toml: [{capability.name}] status {capability.status!r}")
        if capability.status == "omitted" and not capability.reason:
            raise Invalid(f"capabilities.toml: [{capability.name}] omitted without a reason")
        if capability.status == "chosen" and not capability.chosen:
            raise Invalid(f"capabilities.toml: [{capability.name}] chosen names no model")
        for model in capability.chosen + capability.alternatives:
            if model not in catalog.models:
                raise Invalid(
                    f"capabilities.toml: [{capability.name}] model {model!r} is not declared"
                )
    for consumer in catalog.consumers.values():
        where = f"consumers.toml: [{consumer.name}]"
        for pin in consumer.pins:
            if not pin.capability:
                raise Invalid(f"{where} pin {pin.key!r} names no capability")
        for name in list(consumer.uses) + [pin.capability for pin in consumer.pins]:
            if name not in catalog.capabilities:
                raise Invalid(f"{where} capability {name!r} is not declared")
        for pin in consumer.settings:
            if pin.runtime not in catalog.runtimes or not pin.setting:
                raise Invalid(f"{where} setting {pin.key!r} needs a declared runtime and a name")
        for pin in consumer.runs:
            if not pin.script:
                raise Invalid(f"{where} run {pin.key!r} names no script")

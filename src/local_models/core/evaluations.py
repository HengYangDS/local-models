"""What a capability declares about its evaluations, and how the command starts one.

An evaluation is either a module of this package, run in the command's own process, or a
measurement script under the capability's `scripts/`, run by file path with `-I` in the Python of
the catalog runtime it names, or in the command's own Python when it names none. A heavy evaluation
keeps the GPU or more than two cores busy, so it starts only inside an ETHOS host ticket.
"""

import os
import sys
from dataclasses import dataclass
from types import ModuleType

from local_models.core import paths
from local_models.core.catalog import Catalog, Invalid

# ETHOS sets this in the environment of a host ticket's child.
TICKET_ENV = "ETHOS_HOST_ADMISSION"


@dataclass(frozen=True)
class Module:
    """A module of this package with `main(argv)`, run in the command's own process."""

    module: ModuleType
    heavy: bool = False


@dataclass(frozen=True)
class Script:
    """A measurement script, its runtime, and the arguments that always come first (a step name)."""

    file: str
    runtime: str = ""
    args: tuple[str, ...] = ()
    heavy: bool = False


def in_ticket(environ=os.environ) -> bool:
    """True when this process runs as the child of an ETHOS host ticket."""
    return bool(environ.get(TICKET_ENV))


def command(script: Script, capability: str, catalog: Catalog) -> list[str]:
    """The command line that runs `script`; Invalid if its runtime is not a declared interpreter."""
    path = os.path.join(paths.scripts(capability), script.file)
    if not script.runtime:
        return [sys.executable, "-I", path, *script.args]
    runtime = catalog.runtimes.get(script.runtime)
    if runtime is None or runtime.kind != "interpreter":
        raise Invalid(
            f"{capability}: {script.file} names runtime {script.runtime!r}, "
            "which runtimes.toml does not declare as an interpreter"
        )
    return [*runtime.python(), "-I", path, *script.args]

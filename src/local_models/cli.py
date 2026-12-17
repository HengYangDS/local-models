"""The `local-models` command: doctor, verify and eval."""

import argparse
import importlib
import pkgutil
import shlex
import subprocess
import sys
import urllib.request
from types import ModuleType

from local_models import capabilities
from local_models.core import catalog, doctor, evaluations, paths, weights


def _doctor(args, out) -> int:
    c = catalog.load()
    found = doctor.runtimes(c, urllib.request.urlopen) + doctor.consumers(c)
    if args.deep:
        found += doctor.weight_records(c)
    for line in found:
        print(line, file=out)
    print(f"{len(found)} difference(s)" if found else "host matches the catalog", file=out)
    return 1 if found else 0


def _verify(args, out) -> int:
    c = catalog.load()
    if args.package not in c.weights:
        print(f"no weight record {args.package!r}; known: {', '.join(sorted(c.weights))}", file=out)
        return 2
    found = weights.differences(c.weights[args.package])
    for line in found:
        print(line, file=out)
    print(f"{args.package}: {'differs' if found else 'matches'}", file=out)
    return 1 if found else 0


def capability_modules() -> dict[str, ModuleType]:
    """Every capability package that declares evaluations, by its catalog name."""
    found = {}
    for info in pkgutil.iter_modules(capabilities.__path__):
        module = importlib.import_module(f"{capabilities.__name__}.{info.name}")
        if hasattr(module, "EVALUATIONS"):
            found[info.name.replace("_", "-")] = module
    return found


def evaluations_of(capability: str) -> dict:
    return capability_modules()[capability].EVALUATIONS


# A refusal to start outside a ticket; an evaluation's own failures keep their small statuses.
NEEDS_TICKET = 75  # EX_TEMPFAIL: nothing ran, and the same command succeeds once admitted


def _eval(args, out, run=subprocess.run) -> int:
    entry = evaluations_of(args.capability)[args.evaluation]
    if entry.heavy and not evaluations.in_ticket():
        # This interpreter, not the `local-models` script: the script is only on PATH inside the
        # repository's environment, and a ticket's child does not run there.
        command = [sys.executable, "-m", "local_models.cli", "eval", args.capability]
        queue = ["ethos", "host", "run", "--wait", "14400", "--root", str(paths.REPO), "--"]
        print(
            f"{args.capability} {args.evaluation} is heavy and runs only inside a host ticket:\n"
            f"  {shlex.join([*queue, *command, args.evaluation, *args.rest])}",
            file=out,
        )
        return NEEDS_TICKET
    if isinstance(entry, evaluations.Module):
        return entry.module.main(args.rest) or 0
    command = evaluations.command(entry, args.capability, catalog.load())
    return run([*command, *args.rest], check=False).returncode


def _list(capability: str | None, out) -> int:
    """Each declared evaluation: where it runs, and whether it needs a host ticket."""
    names = [capability] if capability else sorted(capability_modules())
    for name in names:
        for evaluation, entry in evaluations_of(name).items():
            where = (
                entry.runtime or "this python"
                if isinstance(entry, evaluations.Script)
                else "in process"
            )
            ticket = "ticket" if entry.heavy else "light"
            print(f"{name:22} {evaluation:16} {where:16} {ticket}", file=out)
    return 0


def parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="local-models", description=__doc__)
    verbs = p.add_subparsers(dest="verb", required=True)
    d = verbs.add_parser("doctor", help="compare this host with the catalog, read-only")
    d.add_argument("--deep", action="store_true", help="also recompute every weight file's hash")
    v = verbs.add_parser("verify", help="recompute one weights package's sizes and hashes")
    v.add_argument("package")
    e = verbs.add_parser("eval", help="run one evaluation of one capability")
    e.add_argument("capability", nargs="?", choices=sorted(capability_modules()))
    e.add_argument("evaluation", nargs="?", help="omit it, or both, to list what can be run")
    e.add_argument("rest", nargs=argparse.REMAINDER, help="the evaluation's own options")
    return p


def main(argv=None, out=None) -> int:
    out = out or sys.stdout
    args = parser().parse_args(argv)
    try:
        if args.verb == "eval" and not args.evaluation:
            return _list(args.capability, out)
        if args.verb == "eval":
            declared = evaluations_of(args.capability)
            if args.evaluation not in declared:
                known = ", ".join(sorted(declared))
                print(
                    f"{args.capability} has no evaluation {args.evaluation!r}; known: {known}",
                    file=out,
                )
                return 2
        return {"doctor": _doctor, "verify": _verify, "eval": _eval}[args.verb](args, out)
    except catalog.Invalid as error:
        print(f"catalog: {error}", file=out)
        return 2


if __name__ == "__main__":
    sys.exit(main())

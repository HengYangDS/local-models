"""The `local-models` command: doctor, verify and eval."""

import argparse
import importlib
import pkgutil
import sys
import urllib.request

from local_models import capabilities
from local_models.core import catalog, doctor, host, weights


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


def evaluations() -> dict[str, object]:
    """Every capability package that offers evaluations, by its catalog name."""
    found = {}
    for info in pkgutil.iter_modules(capabilities.__path__):
        module = importlib.import_module(f"{capabilities.__name__}.{info.name}")
        if hasattr(module, "EVALUATIONS"):
            found[info.name.replace("_", "-")] = module
    return found


def _eval(args, out) -> int:
    module = evaluations()[args.capability]
    entry = module.EVALUATIONS[args.evaluation]
    if getattr(entry, "HEAVY", False) and not host.in_ticket():
        print(
            f"{args.capability} {args.evaluation} keeps the GPU busy and runs only inside a host "
            "ticket: ethos host run --wait 14400 --root <repository> -- local-models eval "
            f"{args.capability} {args.evaluation} ...",
            file=out,
        )
        return 3
    return entry.main(args.rest)


def parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="local-models", description=__doc__)
    verbs = p.add_subparsers(dest="verb", required=True)
    d = verbs.add_parser("doctor", help="compare this host with the catalog, read-only")
    d.add_argument("--deep", action="store_true", help="also recompute every weight file's hash")
    v = verbs.add_parser("verify", help="recompute one weights package's sizes and hashes")
    v.add_argument("package")
    e = verbs.add_parser("eval", help="run one evaluation of one capability")
    table = evaluations()
    e.add_argument("capability", choices=sorted(table))
    e.add_argument("evaluation")
    e.add_argument("rest", nargs=argparse.REMAINDER, help="the evaluation's own options")
    return p


def main(argv=None, out=None) -> int:
    out = out or sys.stdout
    args = parser().parse_args(argv)
    try:
        if args.verb == "eval":
            module = evaluations()[args.capability]
            if args.evaluation not in module.EVALUATIONS:
                known = ", ".join(sorted(module.EVALUATIONS))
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

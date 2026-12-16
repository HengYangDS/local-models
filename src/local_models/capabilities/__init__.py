"""One package per model capability, named as in `catalog/capabilities.toml`.

A capability that can be evaluated declares `EVALUATIONS`, a mapping from an evaluation's name to a
`core.evaluations.Module` (a module of this package, run in process) or a `Script` (a measurement
script under the capability's `scripts/`, run in the Python of the runtime it names). The command
reads the declarations; no document or script says which interpreter runs what.
"""

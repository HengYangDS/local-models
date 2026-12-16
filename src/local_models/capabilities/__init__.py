"""One package per model capability, named as in `catalog/capabilities.toml`.

A capability package that can be evaluated exposes `EVALUATIONS`: a mapping from an evaluation's
name to a module with `main(argv) -> int` and, when it keeps the GPU busy, `HEAVY = True`.
"""

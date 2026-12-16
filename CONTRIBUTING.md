# Contributing

`AGENTS.md` states what this repository is and the rules every change follows; read it first. This
file adds only how to set up a checkout and run the checks.

## Set up

```bash
mise install --locked
mise run bootstrap
```

`bootstrap` synchronizes the Python environment from `uv.lock`. The package depends on the standard
library alone; pytest and its plugins are development tools.

## Check before you commit

```bash
mise run check
```

`check` verifies the lock, formatting and lint, runs the suite with coverage, validates the
specifications and checks the Markdown. `mise run fix` applies the formatters and regenerates the
lockfiles. Neither loads a model.

## Changes

A change to behavior is described first in `openspec/changes/`, as a Change of its own, and is
archived into `openspec/specs/` when it lands. Commit subjects are conventional (`feat(scope): ...`)
and every commit is signed.

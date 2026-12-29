# Working in this repository

Use the installed ETHOS product. Run `ethos status --json` in the target worktree and follow its current result; the version-matched guidance it reports under `governance_context.agent_guidance.path` is the operating contract. OpenSpec owns accepted Change intent and its task progress. Before changing tracked files, obtain a passing current `ethos lane prewrite` decision for the exact root and paths. This file grants no mutation authority, and no host state, projection or visible Work Lane does.

The shared writing and execution rules for this host's repositories and the directory-family
rules live outside this repository. This file holds only this repository's own rules. Daily work
records, working plans and superseded snapshots are not tracked here: they belong in local
evidence under `build/evidence/`.

## What goes where

- `catalog/` is the one source of current state: capabilities and their chosen models, models,
  runtimes, consumers and weight records. A page explains a catalog fact; it never restates it.
  When a model, a runtime version or a consumer's pin changes, change the catalog first and run
  `local-models doctor`. Run it at the start of each day's work and before a measurement
  too: other sessions upgrade runtimes and change consumers without telling this repository.
- A capability is named for its effect for the caller. Its evaluations are declared in
  `src/local_models/capabilities/<capability>/__init__.py`, its conclusion is
  `docs/reference/capabilities/<capability>.md`, and its dated measurements are under
  `docs/research/capabilities/<capability>/`. A new capability adds all three and a catalog
  entry.
- `build/` is generated and never committed: weights, evaluation output, work files. Raw output
  stays in `build/evidence/`; what must last goes into `docs/` and cites the file.

## Evaluations

- Run an evaluation with `local-models eval <capability> <evaluation>`; it starts the script in
  the interpreter its runtime declares in `catalog/runtimes.toml`. Do not call a script's path
  directly.
- A measurement script in `scripts/` imports only the standard library, its runtime's library,
  its siblings and the shared core modules `local_models.core.paths`,
  `local_models.core.fixtures`, `local_models.core.host`, `local_models.core.catalog` and
  `local_models.core.screen`, and parses as Python 3.11 so that every runtime can run it; the
  suite checks this. Diagnostics go through `local_models.core.screen` to standard error; a
  script writes no result to standard output (argparse's help text is not a result). Its first two
  lines add its own directory and `src/` to `sys.path`, because it runs under `-I`. Paths come
  from `local_models.core.paths`, shared corpora from `fixtures/`, host readings from
  `local_models.core.host` and a pinned snapshot from `catalog.Model.snapshot()`, never from
  hard-coded host paths or another script's source. A sibling report path is derived with
  `local_models.core.paths.derived`.
- A script that calls Ollama sets `num_ctx` from its longest prompt. The other evidence rules
  are [docs/governance/evidence.md](docs/governance/evidence.md).

## Host admission

Heavy work runs under an ETHOS host ticket: one command per ticket, swap and pressure read before
entry, START sent as soon as the queue file is read, DONE when it ends. How to queue and read the
three times is in [Running on this host](docs/guides/running-on-this-host.md); the rules
themselves are the host's.

## Weights

Downloads pin a revision. After downloading or replacing a package, update its revision in
`catalog/models.toml` and its record in `catalog/weights/` in the same commit, and run
`local-models verify <package>`.

## Writing and checks

- Everything is in English: code, comments, command output and documents. Chinese stays only
  where it is data (fixtures, a script's prompts and labels) or the owner's
  quoted words in dated research.
- Run `mise run check` before committing: lock, formatting, lint, the suite with coverage,
  OpenSpec and Prettier on all Markdown. After adding a table column, let Prettier realign it.
- Read a third-party tool's own source or configuration once before writing a conclusion about
  how it behaves, or a request or an input that depends on how it behaves.
- A command written into this file is first run here once along a path with no side effects
  (a refusal, `--help`, a dry run).

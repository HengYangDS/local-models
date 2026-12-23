## Why

Nothing runs the instruction-extraction sidecar. symphron, its only consumer, removed its judge on
2026-12-19 (its Change `destinations`) because the judge added a model call and two ledgers for a
reading that a person still had to reconcile. The sidecar is 3,412 of the 17,291 lines of Python
under `src/local_models` and `tests`, has its own specification, and agreed with the labels on the
level of a message 96 times in 186. Every rule change and every release has to carry it along.

The owner decided on 2026-12-23 to retire it.

## What Changes

- **BREAKING** `local-models eval instruction-extraction` and its eight evaluations are removed, with
  the package `local_models.capabilities.instruction_extraction`, its tests and its reference page.
- The `judge-sidecar` capability of the specification is retired. Three requirements of
  `evaluations` lose what only the judge did.
- `catalog/capabilities.toml` keeps `instruction-extraction` with the status `omitted` and the reason.
- The research pages stay, with a note of the retirement; so do the measurements under
  `build/evidence/`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `judge-sidecar`: retired; all six requirements are removed.
- `evaluations`: the clauses about the replay target, the transcript context and the judged batch are
  removed; the rule about checking a path continues under a new name.

## Impact

- `src/local_models/capabilities/instruction_extraction/`,
  `tests/capabilities/instruction_extraction/`, `tests/test_cli.py`
- `catalog/capabilities.toml`, a comment in `catalog/runtimes.toml`, `.ethos/profile.toml`
- `docs/reference/capabilities/instruction-extraction.md` and `README.md` beside it,
  `docs/reference/consumers.md`, `docs/guides/running-on-this-host.md`,
  `docs/research/instruction-extraction/`, `AGENTS.md`, `CHANGELOG.md`

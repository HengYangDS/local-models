## Why

ETHOS's Screen Surface contract (product design contract, `## Screen Surface`) requires a
command's result on standard output as a 2-space indented JSON document or a human frame, and
diagnostics that are not a result as log records on standard error through the language's
structured logger, configured once in the repository's presentation module. The fleet scan of
2026-12-21 reports 47 `screen-output` gaps in `src/local_models/capabilities/`: measurement
scripts and the instruction-extraction modules print progress lines and compact `{"event": ...}`
JSON to standard output, `judge.py` prints its answer as compact JSON, and nothing uses a logger.

## What Changes

- A new shared module `local_models.core.screen` is the package's presentation logger: it
  configures the `local_models` logger once, writes records to standard error as one JSON object
  per line when standard error is not a terminal (`LOG_FORMAT=human` overrides) and as a
  human-readable line when it is (`LOG_FORMAT=json` overrides), and enables debug records with
  `LOG_LEVEL=debug`. Scripts log through `screen.event(name, **fields)` and
  `screen.info`, `screen.warn`, `screen.error`, `screen.debug`.
- The 47 flagged files stop printing: progress lines and event lines become log records on
  standard error through `screen`. `judge.py`, a single-file standard-library sidecar, keeps its
  own write to standard output and renders its answer as a Screen Surface document: two spaces of
  indent, `schema_version` 1 then `ok` true before the answer fields, one trailing newline.
- `tests/capabilities/test_declarations.py` and `AGENTS.md` name `local_models.core.screen` among
  the shared core modules a script may import.
- The `judge-sidecar` specification states the answer document's shape.

## Capabilities

### New Capabilities

None: the logger is a shared core module, and no new capability is declared.

### Modified Capabilities

- `judge-sidecar`: the answer on standard output is a Screen Surface document headed by
  `schema_version` and `ok`.

## Impact

- `src/local_models/core/screen.py` (new)
- The 47 flagged files under `src/local_models/capabilities/`
- `tests/core/test_screen.py` (new), `tests/capabilities/test_declarations.py`, and the capability
  tests that read a script's standard output
- `AGENTS.md`

Out of scope: the `[screen] modules` declaration in `.ethos/profile.toml`. The pinned ETHOS
0.2.0-beta.15 rejects the `[screen]` section (`extra="forbid"`); the declaration lands once an
ETHOS release containing Screen Surface (v0.2.0-beta.18) is published and the mise pin is raised.
Until then `judge.py` is reported as the one remaining `screen-output` gap, because it owns its
own standard output.

Breaking: a diagnostic line no longer appears on standard output, and a log record gains `time`
and `level` (an event keeps `event` and its fields); `judge.py`'s answer gains `schema_version`
and `ok` and is indented. A reader that parses the sidecar's standard output as one JSON object
is unaffected.

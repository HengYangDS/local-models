## Context

ETHOS's Screen Surface contract (`docs/governance/product-design-contract.md` in the ETHOS
repository) defines one screen surface for a command: a result is one value rendered as a human
frame or as a machine document on standard output (2-space indent, `schema_version` first, then
`ok` or the closed verdict), and diagnostics that are not a result are log records on standard
error through the language's structured logger, configured once in the repository's presentation
module. The reporting obligation `screen-output` flags a direct standard-output write outside
`[screen] modules` and a compact `json.dumps` written to standard output anywhere.

The ETHOS fleet scan of 2026-12-21 reports 47 `screen-output` gaps in this repository: 47 files
under `src/local_models/capabilities/` with 123 compact-JSON prints and 146 plain prints. None
writes to standard error or uses `logging`. The repository pins ETHOS 0.2.0-beta.15, whose
profile model forbids unknown sections and has no `screen` field, so `.ethos/profile.toml`
cannot carry `[screen] modules` yet.

## Goals / Non-Goals

**Goals:** every diagnostic these 47 files emit is a structured log record on standard error
through one presentation module; `judge.py`'s answer is a Screen Surface document; the static
obligation reports no gap in these files; `local_models.core.screen` is part of the shared core
the script allowlist names.

**Non-Goals:** declaring `[screen] modules` in `.ethos/profile.toml` (blocked on the ETHOS
release; the declaration names `src/local_models/capabilities/instruction_extraction/judge.py`,
the one module that still writes standard output); changing the `local-models` CLI's output (its
`print(..., file=out)` is not reported); changing what a script measures or writes to
`build/evidence/`.

## Decisions

- **All 47 files' prints are diagnostics, not results.** A measurement script's result is the
  report file it writes under `build/evidence/`; its lines are progress, events and summaries.
  Two scripts had no report file: `asr_zh_numbers.py` printed its normalisation examples and
  `reorder_regions.py --dry-run` its preview; both print progress to the terminal only, and their
  lines become log records too.
  The one command whose standard output is a result is `judge.py`, whose answer symphron reads.
  So every flagged print becomes a log record on standard error, and only `judge.py` keeps a
  standard-output write.
- **One presentation module: `local_models.core.screen`.** It imports the standard library only
  and parses as Python 3.11, because scripts import it under `-I` in their runtime's interpreter.
  Its handler resolves `sys.stderr` at emit time, so a caller that replaces `sys.stderr` (pytest's
  capture) receives the records; the format is chosen for each record from `LOG_FORMAT` and
  `sys.stderr.isatty()`); the level is read from `LOG_LEVEL` per record (info by default, debug
  when the caller sets `LOG_LEVEL=debug`). A field named like one of the record's own keys is
  dropped.
- **Events keep their names and fields.** `{"event": "scored", ...}` becomes
  `screen.event("scored", ...)`, written as one JSON object per line on a non-terminal stderr:
  `time`, `level`, `event`, then the fields. The `utc` field callers passed by hand is dropped;
  the record's `time` is its one timestamp. A plain line becomes `screen.info(message)` and is
  written as `message` with `level`. The human rendering is the message (or the event name and
  `key=value` fields), with `warn:`, `error:` or `debug:` put in front of a non-info record.
- **`judge.py` stays a single-file standard-library sidecar.** Its specification forbids a
  package dependency and symphron runs it by file path with the system Python, so it does not
  import `screen`. Its one presentation is the answer document it writes: `schema_version` 1 and
  `ok` true ahead of the answer's own keys, `indent=2`, one newline; `--dry-run` writes the same
  document with `system` and `user`. It is the module the later `[screen] modules` declaration
  names.
- **The allowlist names the new core module.** `tests/capabilities/test_declarations.py` gains
  `local_models.core.screen` in both allowlists and among the files it parses as Python 3.11 and
  compiles with the oldest runtime, and `AGENTS.md` lists it with the other shared core modules.

## Risks / Trade-offs

- Diagnostic lines move from standard output to standard error and gain `time` and `level`; a
  person or ticket that read them on standard output sees them on standard error, and a tool that
  parsed the old compact event shape reads JSON records instead. The repository's tests are
  updated; no evidence file changes.
- `judge.py`'s answer gains two leading keys and indentation. The specification is updated; a
  consumer that reads the object by its named keys is unaffected.
- Until the ETHOS release and pin update, the static scan reports `judge.py` as a `screen-output`
  gap; that is the declared module waiting for its declaration, not a missing repair.

## Open questions

- When the pinned ETHOS accepts `[screen]`, add
  `modules = ["src/local_models/capabilities/instruction_extraction/judge.py"]` to
  `.ethos/profile.toml` in the Change that raises the pin, and confirm the scan reports the
  repository clean.

# evaluations Specification

## Purpose

How a capability declares its evaluations and how the command runs them: in which interpreter, under which host admission, and what the test suite checks without loading a model.

## Requirements

### Requirement: Each evaluation declares where it runs

A capability SHALL declare each of its evaluations in its package, either as a module of this
package run in the command's own process or as a measurement script with the catalog runtime whose
Python runs it. A script that needs only the standard library SHALL name no runtime and run in the
command's own interpreter.

#### Scenario: A script evaluation is run

- **WHEN** `local-models eval <capability> <evaluation>` names a script evaluation
- **THEN** the command starts the script by file path with `-I` in the Python of the runtime it
  declares, passes the remaining arguments through, and exits with the script's status

#### Scenario: A script names a runtime the catalog does not declare

- **WHEN** a capability declares a script with a runtime missing from `catalog/runtimes.toml`
- **THEN** the suite fails naming the capability, the evaluation and the runtime

### Requirement: Heavy evaluations run only under host admission

An evaluation that its capability declares heavy SHALL refuse to start unless it runs inside a host
admission ticket, and SHALL say how to queue one.

#### Scenario: A heavy evaluation started directly

- **WHEN** a heavy evaluation is started outside a ticket
- **THEN** the command exits 75 (`EX_TEMPFAIL`) before starting anything and prints the command
  that queues it, which runs in a ticket's child without the repository's environment

### Requirement: The suite loads no model

The repository's test suite SHALL exercise every product module and check every measurement script
without loading a model or reaching a model server. A script is checked for its declaration, for
syntax that its oldest runtime parses, and for importing nothing of this package beyond the shared
core modules.

#### Scenario: The suite runs on a host without models

- **WHEN** the suite runs with no model server running and no weights present
- **THEN** it passes

### Requirement: A script imports only the shared core modules

A measurement script SHALL import nothing of this package beyond the shared core modules its
interpreter can load: `local_models.core.paths`, `local_models.core.fixtures`,
`local_models.core.host` and `local_models.core.catalog`. Each of those modules SHALL parse as
Python 3.11 and compile in the oldest declared runtime.

#### Scenario: A script imports a module outside the shared core

- **WHEN** a measurement script imports a `local_models` module other than the four shared core
  modules
- **THEN** the suite fails naming the script and the module

#### Scenario: The shared core compiles in the oldest runtime

- **WHEN** the oldest declared runtime compiles the four shared core modules
- **THEN** it accepts every one

### Requirement: A derived report path never equals its input

A measurement script that writes a sibling report derived from a file it read SHALL derive the
name through `local_models.core.paths.derived`, and `derived` SHALL stop the run, naming the path
and the pattern, when the replacement leaves the name unchanged.

#### Scenario: The replacement leaves the path unchanged

- **WHEN** `paths.derived` is given a source path whose name does not change under its pattern
  and replacement
- **THEN** it exits with a message naming the source and the pattern, and writes nothing

#### Scenario: The replacement names a sibling report

- **WHEN** a script derives `judge-1.json` from `gen-1.json` with the replacement `/gen-` to
  `/judge-`
- **THEN** `paths.derived` returns the sibling path `judge-1.json` in the same directory

### Requirement: A measurement reports the quantity it names

Every measurement script SHALL report the quantity its label names. A parsing, metric or report
function of a measurement script SHALL be a module-level function covered by a test that runs
without a model. Where a corrected measurement changes a published number, the capability page
and dated research page SHALL state the new number, the date and the correction.

#### Scenario: A metric is reported under the wrong quantity

- **WHEN** a script reports a scaled noise metric, a joined sentence, a parsed numeral count or a
  selection of items under a label that names a different set
- **THEN** the model-free test for that function fails until the function computes the named set

### Requirement: A long run keeps every finished row

An evaluation that calls a model per item SHALL create its output directory before its first
call, append one JSONL row per finished item as it completes, and derive its summary from those
rows. When a summary is written to a derived report, it SHALL be written even when an earlier
optional output's parent directory did not exist.

#### Scenario: A call fails near the end of a run

- **WHEN** an evaluation fails at a later item
- **THEN** the rows of every earlier finished item remain in the JSONL output

### Requirement: A destructive operation checks its target

An evaluation that deletes, overwrites or reuses a path SHALL check that path first: a replay
target is deleted only when it carries the replay's own marker and `--check` deletes nothing;
reordering regions writes a new output and refuses to overwrite its input; the OCR pipeline
fails when its server child exits and verifies the served model id before it sends a request.

#### Scenario: The replay target lacks the replay marker

- **WHEN** the live replay is pointed at an existing directory without its marker file
- **THEN** it exits with an error and deletes nothing

### Requirement: Invalid input exits non-zero

A measurement or evaluation command SHALL exit non-zero with a message when an argument value is
unknown (an unknown corpus, shape or variant), when its required input is empty, or when a batch
cannot be written; it SHALL NOT print a success summary for an empty result. A missing previous
message id in a transcript SHALL record a null context instead of another message's context.

#### Scenario: An unknown corpus value is given

- **WHEN** a speech-recognition script is given a corpus name it does not know
- **THEN** it exits non-zero naming the value and writes nothing

### Requirement: A failed model call is retried on resume

A judged batch SHALL NOT treat a row whose model call failed as done: a resumed run judges that
sample again. Each judged row SHALL record how long its request took.

#### Scenario: A resumed batch contains a failed call

- **WHEN** a judged output file has a row whose abstain reason starts "model call failed"
- **THEN** the next run judges that sample again and appends its new row

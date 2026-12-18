## ADDED Requirements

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

# judge-sidecar Specification

## Purpose

The instruction-extraction sidecar, which a caller starts by file path: its request and answer, its deadline, and when it abstains instead of judging.

## Requirements

### Requirement: The sidecar answers every request with a proposal or an abstention

The judge sidecar SHALL read one JSON request on standard input and write exactly one JSON object on
standard output, and SHALL exit 0. When it cannot judge (the model is unreachable or not loaded, the
deadline passes, the output is not valid or has an unexpected shape, the message is relayed, or any
other error occurs while calling the model or validating its answer) it SHALL answer `ambiguous`
with the reason.

#### Scenario: The model does not answer in time

- **WHEN** the model has not answered before the request's deadline
- **THEN** the sidecar writes `ambiguous` with the reason "deadline reached; no proposal" and exits 0

#### Scenario: A relayed message

- **WHEN** the request's message has origin class `relayed`
- **THEN** the sidecar abstains without calling the model

#### Scenario: The answer has an unexpected shape

- **WHEN** the model returns a JSON object whose fields fail validation (for example a non-numeric
  confidence or a list where an object is expected)
- **THEN** the sidecar writes `ambiguous` with a reason naming the invalid answer and exits 0

#### Scenario: The model call raises an unexpected error

- **WHEN** the model call raises an error other than the deadline (for example a protocol error)
- **THEN** the sidecar writes `ambiguous` with a reason starting "model call failed" and exits 0

### Requirement: The sidecar runs with the standard library only

The sidecar SHALL run as a single file on the host's Python 3.14 with no package installed, so that
its caller's command line names only the interpreter and the file.

#### Scenario: Started outside the repository's environment

- **WHEN** the sidecar is run by file path with the system's Python 3.14 and no virtual environment
- **THEN** it starts and answers

### Requirement: The sidecar yields to another loaded model

The sidecar SHALL NOT load its model when the model server holds any other model. It SHALL then
answer `ambiguous`, and SHALL start a detached warm-up load only when no model is loaded and the
host's memory readings admit it.

#### Scenario: Another model is loaded

- **WHEN** the model server holds a different model
- **THEN** the sidecar abstains and sends no load request

### Requirement: A rendered answer form splits at its own marker

The sidecar SHALL parse a rendered reply to a decision form using the marker the card renderer
writes to separate its parts, and SHALL NOT split on a word that can occur inside the question
text. A question that contains the word 决定 SHALL reach the model or the caller whole.

#### Scenario: A question contains the word used by the form's prose

- **WHEN** a rendered question reads "这个决定是谁做的？" and the form's marker precedes the
  question's id
- **THEN** the parsed question is the whole text "这个决定是谁做的？"

### Requirement: Ledger JSONL splits on a newline only

The shared ledger reader SHALL split a JSON-lines file on the line-feed character and skip blank
lines, so that a value containing U+2028, U+2029 or U+0085 stays in its own record.

#### Scenario: A message contains a Unicode line separator

- **WHEN** a ledger row's text contains U+2028
- **THEN** the reader returns that row as one object rather than failing to parse two fragments

### Requirement: The sidecar's answer is a Screen Surface document

The judge sidecar SHALL write its answer on standard output as one JSON document with two spaces
of indent, opening with `schema_version` (1) and `ok` (true) before the answer's own fields, and
ending with one newline.

#### Scenario: The answer is a document

- **WHEN** the sidecar answers any request
- **THEN** standard output parses as one JSON object whose first two keys are `schema_version`
  with the integer 1 and `ok` with the boolean true, and whose last byte is a newline

#### Scenario: A dry run writes the prompt as a document

- **WHEN** the sidecar is asked with `--dry-run`
- **THEN** it calls no model and writes one document with `schema_version` 1, `ok` true, `system`
  and `user`

## MODIFIED Requirements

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

## ADDED Requirements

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

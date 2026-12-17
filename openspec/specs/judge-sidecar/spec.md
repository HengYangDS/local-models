# judge-sidecar Specification

## Purpose

The instruction-extraction sidecar symphron runs: its request and answer, its deadline, and when it abstains instead of judging.

## Requirements

### Requirement: The sidecar answers every request with a proposal or an abstention

The judge sidecar SHALL read one JSON request on standard input and write exactly one JSON object on
standard output, and SHALL exit 0. When it cannot judge (the model is unreachable or not loaded, the
deadline passes, the output is not valid, or the message is relayed) it SHALL answer `ambiguous`
with the reason.

#### Scenario: The model does not answer in time

- **WHEN** the model has not answered before the request's deadline
- **THEN** the sidecar writes `ambiguous` with the reason "deadline reached; no proposal" and exits 0

#### Scenario: A relayed message

- **WHEN** the request's message has origin class `relayed`
- **THEN** the sidecar abstains without calling the model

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

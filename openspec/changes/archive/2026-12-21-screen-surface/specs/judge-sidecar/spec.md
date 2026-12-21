## ADDED Requirements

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

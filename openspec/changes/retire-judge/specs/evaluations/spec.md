## ADDED Requirements

### Requirement: A run checks a path before it deletes, overwrites or reuses it

An evaluation that deletes, overwrites or reuses a path SHALL check that path first: reordering regions
writes a new output and refuses to overwrite its input; the OCR pipeline fails when its server
child exits and verifies the served model id before it sends a request.

#### Scenario: The output of a reordering is its input

- **WHEN** the reordering of regions is given its input's own directory as the output
- **THEN** it exits with an error and leaves the input unchanged

## MODIFIED Requirements

### Requirement: Invalid input exits non-zero

A measurement or evaluation command SHALL exit non-zero with a message when an argument value is
unknown (an unknown corpus or variant), when its required input is empty, or when a batch
cannot be written; it SHALL NOT print a success summary for an empty result.

#### Scenario: An unknown corpus value is given

- **WHEN** a speech-recognition script is given a corpus name it does not know
- **THEN** it exits non-zero naming the value and writes nothing

## REMOVED Requirements

### Requirement: A destructive operation checks its target

**Reason**: The only deletion it named was the live replay's, which is retired with the judge. The rest of the
requirement continues as "A run checks a path before it deletes, overwrites or reuses it".
**Migration**: None.

### Requirement: A failed model call is retried on resume

**Reason**: Only the judged batch of `instruction-extraction` resumed a run, and it is retired.
**Migration**: None.

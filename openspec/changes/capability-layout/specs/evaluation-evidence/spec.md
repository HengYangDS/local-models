## ADDED Requirements

### Requirement: An evaluation refuses to write degenerate evidence

An evaluation SHALL NOT write a result whose truth set is empty, whose denominator is zero, or that
contains a NaN, and SHALL exit with a non-zero status naming the condition.

#### Scenario: No case has a positive label

- **WHEN** an evaluation's selected cases contain no positive label for a metric it reports
- **THEN** it writes no result file and exits non-zero naming the metric

### Requirement: Evidence records what produced it

Every result an evaluation writes SHALL record the capability, the evaluation, the model and its
runtime, the case count, the inputs' identity, and start and end times in UTC.

#### Scenario: Two runs disagree

- **WHEN** two results for the same capability and model report very different numbers
- **THEN** their files show whether their inputs and model were the same

### Requirement: Heavy evaluations run only under host admission

An evaluation that the catalog marks heavy SHALL refuse to start unless it runs inside a host
admission ticket, and SHALL say how to queue one.

#### Scenario: A heavy evaluation started directly

- **WHEN** a heavy evaluation is started outside a ticket
- **THEN** it exits non-zero before loading any model and prints the command that queues it

### Requirement: The suite loads no model

The repository's test suite SHALL exercise every evaluation and every model adapter without loading a
model or reaching a model server.

#### Scenario: The suite runs on a host without models

- **WHEN** the suite runs with no model server running and no weights present
- **THEN** it passes

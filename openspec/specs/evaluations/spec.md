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
syntax that its oldest runtime parses, and for importing nothing of this package beyond the paths
and the fixtures.

#### Scenario: The suite runs on a host without models

- **WHEN** the suite runs with no model server running and no weights present
- **THEN** it passes

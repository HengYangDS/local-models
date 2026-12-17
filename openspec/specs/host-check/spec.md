# host-check Specification

## Purpose

The read-only commands that compare this host with the catalog: runtimes and their versions, consumers' pins and shared-runtime settings, and the per-file identity of downloaded weights.

## Requirements

### Requirement: The host check is read-only

`local-models doctor` SHALL compare this host with the catalog without writing, loading or unloading
anything, and SHALL exit with status 0 when everything matches and 1 when anything differs, listing
each difference with the catalog key it concerns.

#### Scenario: A declared runtime is missing

- **WHEN** a runtime that the catalog declares is not installed at its declared path or version
- **THEN** `doctor` exits 1 and names the runtime, the expected value and the observed one

#### Scenario: A consumer's pin differs from the chosen model

- **WHEN** the value at a consumer's declared pin differs from the model its capability has chosen
- **THEN** `doctor` exits 1 and names the consumer, the pin's file and key, and both values

#### Scenario: Nothing differs

- **WHEN** every runtime, model and pin matches the catalog
- **THEN** `doctor` exits 0 and makes no network request other than reading the local model servers' status

### Requirement: The shared-runtime settings of every caller are reported

`doctor` SHALL report, for each runtime that the catalog marks as shared, the keep-alive and option
values each declared caller sends, so that a caller that overrides the others is visible.

#### Scenario: Two callers send different keep-alive values

- **WHEN** two consumers of one shared runtime send different keep-alive values
- **THEN** `doctor` lists both values with their callers and marks the runtime as conflicting

### Requirement: Weight identity is verified file by file

`local-models verify <package>` SHALL recompute the size and SHA-256 of every file recorded for that
package and SHALL exit 1 naming each recorded file that is missing or different. A file present
but not recorded is not reported. `doctor --deep` SHALL do the same for every recorded package.

#### Scenario: A weight file changed on disk

- **WHEN** one recorded file's SHA-256 differs from its record
- **THEN** `verify` exits 1 and names the file, the recorded hash and the observed hash

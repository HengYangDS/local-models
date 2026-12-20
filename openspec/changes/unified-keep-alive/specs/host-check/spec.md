## MODIFIED Requirements

### Requirement: The shared-runtime settings of every caller are reported

`doctor` SHALL report, for each runtime that the catalog marks as shared, the keep-alive and option
values each declared caller sends, so that a caller that overrides the others is visible. When a
shared runtime declares a keep-alive value, `doctor` SHALL compare every declared caller's
keep-alive with it, report each caller that sends another value, and report when no declared caller
sends one. For a setting the runtime does not declare, `doctor` SHALL report callers that send
different values.

#### Scenario: Two callers send different keep-alive values

- **WHEN** two consumers of one shared runtime that declares no keep-alive value send different
  keep-alive values
- **THEN** `doctor` lists both values with their callers and marks the runtime as conflicting

#### Scenario: A caller differs from the declared keep-alive value

- **WHEN** a shared runtime declares a keep-alive value and a declared caller sends another value
- **THEN** `doctor` exits 1 and names the runtime, the declared value, and each such caller with
  the value it sends

#### Scenario: A declared keep-alive has no declared caller

- **WHEN** a shared runtime declares a keep-alive value and no consumer declares that setting
- **THEN** `doctor` exits 1 and names the runtime and the declared value

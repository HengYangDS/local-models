## MODIFIED Requirements

### Requirement: The shared-runtime settings of every caller are reported

`doctor` SHALL check the keep-alive and option values each declared caller sends to a runtime that
the catalog marks as shared, so that a caller that overrides the others is visible. For a setting
the runtime does not declare, it SHALL report callers that send different values. When a shared
runtime declares a keep-alive value, it SHALL check every declared caller's keep-alive against it.

#### Scenario: Two callers send different keep-alive values

- **WHEN** two consumers of one shared runtime that declares no keep-alive value send different
  keep-alive values
- **THEN** `doctor` lists both values with their callers and marks the runtime as conflicting

#### Scenario: A caller differs from the declared keep-alive value

- **WHEN** a shared runtime declares a keep-alive value and a declared caller sends another value
- **THEN** `doctor` exits 1 and names the runtime, the declared value, and each such caller with
  the key it reads and the value it sends

#### Scenario: A declared keep-alive has no declared caller

- **WHEN** a shared runtime declares a keep-alive value and no consumer declares that setting
- **THEN** `doctor` exits 1 and names the runtime and the declared value

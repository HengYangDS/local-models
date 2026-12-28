## ADDED Requirements

### Requirement: A public peer declares its public namespace

While the GitHub repository is public, its peer SHALL declare the role `public_distribution`.

#### Scenario: The declaration is read

- **WHEN** the GitHub repository's visibility is public and `.ethos/release.toml` is read
- **THEN** the GitHub peer's role is `public_distribution`

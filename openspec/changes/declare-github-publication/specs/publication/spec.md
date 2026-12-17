## Purpose

Where the repository is published, declared once.

## ADDED Requirements

### Requirement: Publication peers are declared once

The repository SHALL name its publication peers in the `publication` table of
`.ethos/release.toml`, and a push of accepted history SHALL go only to a peer declared there.

#### Scenario: Accepted `dev` is published to GitHub

- **WHEN** `ethos publish --ref refs/heads/dev --probe-remote` runs on accepted `dev`
- **THEN** the command names the GitHub peer and its remote `origin` instead of reporting
  `publication_peers_missing`

#### Scenario: A peer claims CI without a CI surface

- **WHEN** a peer declares the `ci_cd` capability and names no CI surface file that exists
- **THEN** ETHOS reports the missing surface and publishes nothing

### Requirement: A private peer claims no public namespace

While the GitHub repository is private, its peer SHALL NOT declare the role
`public_distribution`.

#### Scenario: The declaration is read

- **WHEN** the GitHub repository's visibility is private and `.ethos/release.toml` is read
- **THEN** the GitHub peer's role is `private_distribution`

# publication Specification

## Purpose

Where the repository is published: the publication peers that `ethos publish` pushes accepted history to, declared once in `.ethos/release.toml`.

## Requirements

### Requirement: Publication peers are declared once

The repository SHALL name its publication peers in the `publication` table of
`.ethos/release.toml`, and a push of accepted history SHALL go only to a peer declared there.

#### Scenario: Accepted `dev` is published to GitHub

- **WHEN** `ethos publish --ref refs/heads/dev --probe-remote --expect-head <sha>` runs from the
  accepted root checked out on `dev`
- **THEN** the command names the GitHub peer and its remote `origin` instead of reporting
  `publication_peers_missing`

### Requirement: A private peer claims no public namespace

While the GitHub repository is private, its peer SHALL NOT declare the role
`public_distribution`.

#### Scenario: The declaration is read

- **WHEN** the GitHub repository's visibility is private and `.ethos/release.toml` is read
- **THEN** the GitHub peer's role is `private_distribution`

### Requirement: A public peer declares its public namespace

While the GitHub repository is public, its peer SHALL declare the role `public_distribution`.

#### Scenario: The declaration is read

- **WHEN** the GitHub repository's visibility is public and `.ethos/release.toml` is read
- **THEN** the GitHub peer's role is `public_distribution`

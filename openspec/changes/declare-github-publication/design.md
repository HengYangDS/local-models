# Design

## Context

ETHOS reads publication peers from `.ethos/release.toml` alone (see proposal.md, Why). A peer
names its provider, a role, the Git remote it pushes to, and its capabilities. The remote `origin`
is the private GitHub repository `HengYangDS/local-models`. The repository has no hosted CI
workflow.

## Goals / Non-Goals

**Goals:**

- One declaration from which `ethos publish` can push accepted `dev` to GitHub.

**Non-Goals:**

- Protecting branches or tags through the declaration, or changing the release mirror. ETHOS's
  defaults already protect `main` and `dev`, and the repository makes no release yet.

## Decisions

- **Role `private_distribution`.** ETHOS checks a role only as an identifier; the one value it
  interprets is `public_distribution`, which history rebuilds use to find the public namespace.
  Other repositories on this host use `public_distribution`, `independent_distribution` and
  `organization_collaboration`, and every one of their GitHub peers is public. This repository
  is private, so it declares a role that says so and claims no public namespace. Alternative:
  copy `public_distribution` from symphron; rejected because it would state a falsehood that a
  rebuild acts on.
- **Capabilities `repository` and `publication`, without `ci_cd`.** `ci_cd` requires a CI
  surface file, and there is none. A hosted workflow is a later Change that adds the capability
  together with its file.
- **`git_remote = "origin"`.** The peer names the remote that exists; renaming it to match other
  repositories would change every clone's configuration for no gain.

## Risks / Trade-offs

- [The repository later becomes public] → The role changes to `public_distribution` in the same
  Change that changes the visibility.

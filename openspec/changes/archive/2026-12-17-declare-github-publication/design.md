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
- **Publish from the accepted root after closeout.** `ethos publish --ref refs/heads/dev` pushes
  the checkout's HEAD to the target branch. The command therefore runs from
  `~/projects/local-models`, checked out on `dev` at the accepted head, once this Change has
  landed, with `--expect-head <accepted-dev-head>`; run from a Work Lane, it would push the
  Change commit instead.

## Risks / Trade-offs

- [The repository later becomes public] → The role changes to `public_distribution` in the same
  Change that changes the visibility.
- [History rebuild while the role is not `public_distribution`] → A rebuild is refused with
  `rebuild_public_peer_unresolved`, because ETHOS finds its public namespace only through a peer
  with that role. No rebuild is planned; a Change that needs one declares the public role first.

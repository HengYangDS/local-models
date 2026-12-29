## Context

This repository is public and managed by ETHOS: `dev` is the accepted branch, `main` the
release branch, and both carry a repository ruleset that forbids deletion and non-fast-forward
updates. On 2026-12-29 tracked work records were removed from the whole history after DR-0005,
which needed a history rewrite, re-signing and a GitHub repository rebuild. ETHOS's own
`lane repair-signature --rebuild` replaces text in paths and cannot delete files, and its
`publish --rebuild` publishes a rebuilt history into an empty peer.

## Goals / Non-Goals

**Goals:** a guide that lets a later maintainer repeat the operation for this repository with
the same checks and the same confirmations.

**Non-Goals:** documenting one-off host paths or the identities of other repositories;
covering a change that adds new history rather than deleting existing paths; changing the
ETHOS product.

## Decisions

- **A guide, not a decision record.** The decision behind the removal is DR-0005; what remains
  is a procedure and its failure points, which a how-to guide owns.
- **Neutral wording.** The guide names tools, commits and the repository's own branches, and no
  host-private path or other repository, as DR-0004 requires.
- **Every step ends with a confirmation.** The guide names what to check after the rewrite,
  after the push and after a repository rebuild, because the failure modes were silent: unsigned
  commits, a stale local `main` pushed in place of the remote one, a ruleset left disabled and
  a hook path left unset.

## Risks / Trade-offs

- Rewriting history changes every commit hash; anything outside Git that records an old hash
  stops resolving. The guide says to check the confirmations before retiring the old state.

## Context

The measurement ran in the `20261227-measure-potion-code-16m` worktree, so the evidence landed
in that worktree's `build/evidence/`. Before the worktree was retired the two files were copied
to `/Users/yheng/projects/local-models/build/evidence/` and their SHA-256 matched. The pages
must point at where the files are now.

## Goals / Non-Goals

**Goals:** both pages name the evidence's current location; the retired worktree is not
presented as a live path.

**Non-Goals:** changing any number, the conclusions, or the evidence files.

## Decisions

- **Name the repository `build/evidence/` and mark the worktree as since retired.** The run's
  worktree is history; the evidence lives in the main checkout.

## Risks / Trade-offs

- None beyond the pages; the evidence copies are verified by hash.

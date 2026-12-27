## Why

The `measure-potion-code-16m` worktree was retired after its Change landed on `dev`, and its
two evidence files were copied to the main checkout's `build/evidence/`. The research page and
the reference page still say the evidence is in the retired worktree, and the corpus sentence
names a worktree path that no longer exists.

## What Changes

- The research page `docs/research/code-retrieval/2026-12-27-potion-code-16m.md` says the
  evidence is under the repository's `build/evidence/` and marks the measurement worktree as
  since retired.
- The reference page `docs/reference/capabilities/code-retrieval.md` drops the worktree
  qualifier from its evidence paths.

## Capabilities

### New Capabilities

None: a path correction; `.openspec.yaml` sets `skip_specs: true`.

### Modified Capabilities

None.

## Impact

- `docs/research/code-retrieval/2026-12-27-potion-code-16m.md`
- `docs/reference/capabilities/code-retrieval.md`

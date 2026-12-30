# Add a release guide

## Why

The 0.2.0 and 0.3.0 releases showed steps that the repository did not write down: `main` moves
only under a release tag, `ethos publish` refuses a probe of `main` and the tag together, and
after closeout `origin/dev` still points at the old head until it is published. Both releases
needed a correction in the middle, and a lane retirement refuses while a shell's working
directory is inside its worktree.

## What Changes

- A new guide, `docs/guides/releasing.md`, states the release steps in order: the release
  Change, the checks and independent read, proof and land, closeout, `ethos land --release`,
  publishing `dev`, `main` and the tag separately, confirming the remote, and retiring the
  lane.
- The guides index links it, and `CHANGELOG.md` records it under `[Unreleased]`.

## Capabilities

### New Capabilities

None: a how-to guide; `.openspec.yaml` sets `skip_specs: true`.

### Modified Capabilities

None.

## Impact

- `docs/guides/releasing.md`, new
- `docs/guides/README.md`
- `CHANGELOG.md`

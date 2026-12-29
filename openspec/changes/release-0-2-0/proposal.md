# Release 0.2.0

## Why

`main` sits at `afedb0c`, while the local release branch is behind it and the accepted branch
`dev` holds 153 commits the release branch does not carry. ETHOS admits a move of the release
branch only when it advances to the current accepted head under a release tag, and `VERSION`
still reads 0.1.0, whose tag `v0.1.0` exists. The unreleased notes in `CHANGELOG.md` record
new surveys, capabilities and the removal of work records from the tracked tree.

## What Changes

- `VERSION` reads 0.2.0.
- `CHANGELOG.md` moves the `[Unreleased]` notes under `## [0.2.0] - 2026-12-29` and leaves
  `[Unreleased]` empty.
- Once the Change lands, `ethos land --release` advances `main` to the accepted head under the
  signed `v0.2.0` tag, and `main` and the tag are published to `origin`.

## Capabilities

### New Capabilities

None: a version bump and a changelog entry; `.openspec.yaml` sets `skip_specs: true`.

### Modified Capabilities

None.

## Impact

- `VERSION`
- `CHANGELOG.md`

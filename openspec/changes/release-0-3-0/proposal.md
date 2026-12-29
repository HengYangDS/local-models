# Release 0.3.0

## Why

`VERSION` reads 0.2.0 at the signed `v0.2.0` tag, and the accepted branch `dev` holds four
recorded additions since then: the `docs/` layout test gate, the music-generation and
video-generation re-runs after the environment rebuild with the lyric error of the re-run
songs, and the guide to rewriting the repository history. The unreleased notes in
`CHANGELOG.md` record them.

## What Changes

- `VERSION` reads 0.3.0.
- `CHANGELOG.md` moves the `[Unreleased]` notes under `## [0.3.0] - 2026-12-29` and leaves
  `[Unreleased]` empty.
- Once the Change lands, `ethos land --release` advances `main` to the accepted head under the
  signed `v0.3.0` tag, and `main` and the tag are published to `origin`.

## Capabilities

### New Capabilities

None: a version bump and a changelog entry; `.openspec.yaml` sets `skip_specs: true`.

### Modified Capabilities

None.

## Impact

- `VERSION`
- `CHANGELOG.md`

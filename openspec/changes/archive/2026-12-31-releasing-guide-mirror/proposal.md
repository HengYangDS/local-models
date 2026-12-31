# Match the release guide to the accepted_ff mirror

## Why

`.ethos/release.toml` now declares `[release] mirror = "accepted_ff"`. With that mirror, closeout
fast-forwards the protected release branch `main` to the accepted head, and `ethos land
--release` takes the accepted head for both coordinates and only signs the tag. The release
guide still describes the earlier flow, where closeout leaves `main` behind and `ethos land
--release` advances it.

## What Changes

- `docs/guides/releasing.md` states that closeout aligns `main` under the mirror, and changes
  the release command to the same head for both coordinates.
- `CHANGELOG.md` records it under `[Unreleased]`.

## Capabilities

### New Capabilities

None: a guide correction; `.openspec.yaml` sets `skip_specs: true`.

### Modified Capabilities

None.

## Impact

- `docs/guides/releasing.md`
- `CHANGELOG.md`

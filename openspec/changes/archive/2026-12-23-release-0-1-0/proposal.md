## Why

`VERSION` reads 0.1.0 and `CHANGELOG.md` accumulates its notes under `[Unreleased]`, but the
repository has no release: the independent release branch `main` still sits on the 2026-12-16
adoption commit, and `.ethos/release.toml` declares no protected release tag. ETHOS refuses to
move or push `main` without a declared tag and a changelog entry for the committed version
(`release_tag_not_declared`). Declaring release tags in turn makes the repository one that
distributes tagged releases, which ETHOS requires to keep a license grant: `LICENSE`, a declared
SPDX expression, and a link from the public entry.

## What Changes

- Declare `[protected_refs] tags = ["v*"]` in `.ethos/release.toml`.
- Release the accumulated notes as `## [0.1.0] - 2026-12-23` in `CHANGELOG.md` and leave
  `[Unreleased]` empty.
- Add the MIT `LICENSE`, declare `license = "MIT"` and `license-files = ["LICENSE"]` in
  `pyproject.toml`, and link the grant from `README.md`.
- Once the Change lands, `ethos land --release` moves `main` to the accepted head under the
  signed `v0.1.0` tag, and `main` and the tag are published to `origin`.

## Capabilities

### New Capabilities

None: a release declaration, a changelog entry and a license grant; `.openspec.yaml` sets
`skip_specs: true`.

### Modified Capabilities

None.

## Impact

- `.ethos/release.toml`
- `CHANGELOG.md`
- `LICENSE`
- `pyproject.toml`
- `README.md`

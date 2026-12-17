## Why

The owner asked on 2026-12-17 for `dev` to be pushed to the repository's GitHub remote. ETHOS
publishes only to peers that the repository declares, and this repository declares none, so
`ethos publish` refuses with `publication_peers_missing`.

## What Changes

- `.ethos/release.toml` declares one publication peer: the private GitHub repository behind the
  remote `origin`, with the capabilities `repository` and `publication`.
- The capability-layout decision record points at its Change's archived path, which it could
  only name in advance when it was written.

## Capabilities

### New Capabilities

- `publication`: where the repository is published, declared once.

### Modified Capabilities

None.

## Impact

- `ethos publish` can push accepted history to GitHub. This Change pushes nothing itself.
- Out of scope: `main`, release tags, a hosted CI workflow, and the release mirror setting.

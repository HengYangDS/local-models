## Why

The repository pins ETHOS 0.2.0-beta.15, whose profile model rejects `[screen]`. The
`screen-surface` Change (`openspec/changes/archive/2026-12-21-screen-surface/design.md`) deferred
the declaration to the Change that raises the pin, so the fleet scan of 2026-12-22 still reports
one `screen-output` gap: `judge.py`, the module that writes the sidecar's answer document. ETHOS
0.2.0-beta.18 is the first release that accepts `[screen] modules` in `.ethos/profile.toml`.

## What Changes

- Raise the pinned ETHOS tool to 0.2.0-beta.18 in `.config/mise/config.toml` and regenerate
  `.config/mise/mise.lock`.
- Declare the repository's screen-writing modules under `[screen]` in `.ethos/profile.toml`.
- The paradigm report on the bumped tool shows no gap.

## Capabilities

### New Capabilities

None: a toolchain pin and a profile declaration; `.openspec.yaml` sets `skip_specs: true`.

### Modified Capabilities

None.

## Impact

- `.config/mise/config.toml`
- `.config/mise/mise.lock`
- `.ethos/profile.toml`

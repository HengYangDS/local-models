## Why

`.config/mise/config.toml` pins ETHOS 0.2.0-beta.18 through `"github:HengYangDS/ethos"`. ETHOS
0.2.0 was published as a stable release tagged `v0.2.0` (peeling to `4521849e`); the owner
approved moving every managed repository to it on 2026-12-23 15:24. The release follows the
standing rebind after each ETHOS release; 0.2.0 adds the CLI Surface contract to ETHOS's own
commands, which this repository's CLI does not adopt in this Change, and reports no new
obligation on this repository.

## What Changes

- In `.config/mise/config.toml`, move the GitHub entry's version from 0.2.0-beta.18 to 0.2.0,
  and lock it again with native `mise lock`; the lock holds 0.2.0 for linux-arm64, linux-x64 and
  macos-arm64 with `provenance = "github-attestations"` and no beta.18 entry.
- Converge the hook runtime to the installed 0.2.0 release with `ethos hook install` under a
  lane receipt and read it back with `ethos status --json`.
- Check the generated projections and the paradigm report under 0.2.0, prove, land, and publish
  `dev`.

## Capabilities

### New Capabilities

None: a toolchain pin and runtime rebind; `.openspec.yaml` sets `skip_specs: true`.

### Modified Capabilities

None.

## Impact

- `.config/mise/config.toml`
- `.config/mise/mise.lock`

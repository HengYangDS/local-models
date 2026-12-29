# Record the remaining video generation re-runs after the environment rebuild

## Why

The video-generation reference page said the ltx-2-mlx environment was rebuilt at its current
path on 2026-12-17 and that only the default LTX-2.3 `generate` run was repeated on 2026-12-29.
On the same day eight more host tickets ran the rest of the evaluation on the rebuilt
environment: the LTX-2.5 default `generate` run, the 8-second clip with LTX-2.3 and with
LTX-2.5, the 16-second clip with LTX-2.5, the vision judge on both default runs, and the
listening check on both default runs. Every ticket exited 0.

## What Changes

- The research page for the rebuilt environment records the LTX-2.5 default run, the 8-second
  and 16-second clips, the judge on both default runs and the listening check on both default
  runs, with their tickets and evidence.
- The video-generation reference page's conclusion, measured and limits sections state the
  re-runs.
- `CHANGELOG.md` records the re-runs under `[Unreleased]`.

## Capabilities

### New Capabilities

None: a dated measurement record; `.openspec.yaml` sets `skip_specs: true`.

### Modified Capabilities

None.

## Impact

- `docs/research/capabilities/video-generation/ltx-after-rebuild.md`
- `docs/reference/capabilities/video-generation.md`
- `CHANGELOG.md`

# Record the 2026-12-30 video checks after the rebuild

## Why

The video-generation page said the image-to-video, two-stage and low-RAM checks were not re-run
after the ltx-2-mlx environment rebuild, and that the judge's frames had not been looked at in
the 2026-12-29 re-run. On 2026-12-30 four host tickets ran the image-to-video clip with LTX-2.3
and with LTX-2.5, the two-stage pipeline with default loading and with `--low-ram`, all exited
0, and the judge's four-frame tiles were looked at by eye.

## What Changes

- The research page records the 2026-12-30 image-to-video, two-stage and low-RAM runs with
  their tickets and evidence, and the visual check of the 2026-12-29 judge's tiles.
- The video-generation reference page's measured and limits sections state the runs and the
  check.
- `CHANGELOG.md` records them under `[Unreleased]`.

## Capabilities

### New Capabilities

None: a dated measurement record; `.openspec.yaml` sets `skip_specs: true`.

### Modified Capabilities

None.

## Impact

- `docs/research/capabilities/video-generation/ltx-after-rebuild.md`
- `docs/reference/capabilities/video-generation.md`
- `CHANGELOG.md`

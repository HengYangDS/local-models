# Record the video generation re-run after the environment rebuild

## Why

The video-generation reference page says the ltx-2-mlx environment was rebuilt at its current
path on 2026-12-17 and that the evaluation was not re-run after the rebuild. On 2026-12-29
`local-models eval video-generation generate` was run again on the rebuilt environment in one
host ticket with LTX-2.3: the six 4-second prompts, the repeated first prompt and the 1280×704
prompt all succeeded, and the repeated clip has the same sha256 as the first.

## What Changes

- A research page records the 2026-12-29 re-run with its figures and evidence.
- The video-generation reference page and its research index link the page; the reference
  page's conclusion qualifies the 2026-12-09 timings and the unproved note states the re-run.
- `CHANGELOG.md` records the re-run under `[Unreleased]`.

## Capabilities

### New Capabilities

None: a dated measurement record; `.openspec.yaml` sets `skip_specs: true`.

### Modified Capabilities

None.

## Impact

- `docs/research/capabilities/video-generation/ltx-after-rebuild.md`, new
- `docs/research/capabilities/video-generation/README.md`
- `docs/reference/capabilities/video-generation.md`
- `CHANGELOG.md`

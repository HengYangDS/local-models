## Why

The published figures for speech recognition under noise come from mlx-audio 0.6.12. The Change
`speech-remeasured` compared recognition of clean speech on 0.6.13 and left noise open.

## What Changes

- A research page of 2026-12-23 compares recognition under noise on 0.6.13 with the run of
  2026-12-17, file by file.
- The reference page and the comment in `catalog/runtimes.toml` say so.

## Capabilities

### New Capabilities

None: a record of a measurement; `.openspec.yaml` sets `skip_specs: true`.

### Modified Capabilities

None.

## Impact

- `docs/research/speech-recognition/`, `docs/research/README.md`
- `docs/reference/capabilities/speech-recognition.md`
- `catalog/runtimes.toml`, `CHANGELOG.md`

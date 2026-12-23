## Why

The Change `ocr-audio-remeasured` compared the English tasks of audio understanding on mlx-audio 0.6.13
and left the Chinese sound questions open. The owner asked for this one evaluation; the emotion
evaluations, music transcription and the listening check of video stay as they are.

## What Changes

- A research page of 2026-12-24 compares the Chinese sound questions on 0.6.13 with the run of
  2026-12-17: the 320 clips answer by answer, and the 75 mixes of speech and background as two runs
  on different audio.
- The reference page and the comment in `catalog/runtimes.toml` say so.

## Capabilities

### New Capabilities

None: a record of a measurement; `.openspec.yaml` sets `skip_specs: true`.

### Modified Capabilities

None.

## Impact

- `docs/research/audio-understanding/`, `docs/research/README.md`
- `docs/reference/capabilities/audio-understanding.md`
- `catalog/runtimes.toml`, `CHANGELOG.md`

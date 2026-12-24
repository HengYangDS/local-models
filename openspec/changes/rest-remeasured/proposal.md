## Why

The Changes `ocr-audio-remeasured` and `chinese-sound-remeasured` compared on mlx-audio 0.6.13 the
speech, OCR and audio evaluations the owner had asked for. Four evaluations of audio understanding,
music generation and video generation were left out. The owner then asked for every remaining
comparison except the Nemotron measurements.

## What Changes

- A research page for each capability records the four runs of 2026-12-24 and compares them with the
  earlier runs: emotion with the options in another order, Chinese emotion, music transcription and
  the listening check of video generation.
- The reference pages, the comment in `catalog/runtimes.toml` and the changelog say what was measured
  again and on which release.

## Capabilities

### New Capabilities

None: a record of measurements; `.openspec.yaml` sets `skip_specs: true`.

### Modified Capabilities

None.

## Impact

- `docs/research/audio-understanding/`, `docs/research/music-generation/`,
  `docs/research/video-generation/` and `docs/research/README.md`
- `docs/reference/capabilities/audio-understanding.md`, `music-generation.md`, `video-generation.md`
- `catalog/runtimes.toml`, `CHANGELOG.md`

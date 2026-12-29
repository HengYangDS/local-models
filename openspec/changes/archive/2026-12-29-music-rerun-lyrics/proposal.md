# Measure the lyric error of the music re-run songs

## Why

The music-generation research page of the 2026-12-29 re-run says the lyric error rate of its
20 songs was not measured: `transcribe` and `rate` were not re-run, so the reference page's
lyric figures rested on the 2026-12-09 songs alone. On 2026-12-29 the new songs were
transcribed with Qwen3-ASR-1.7B on mlx-audio 0.6.13 and rated.

## What Changes

- The research page records the transcription and rating of the re-run songs: lyric error
  median 9.4% in Chinese and 7.3% in English, worst 26.6% and 20.7%.
- The music-generation reference page states the re-run songs' lyric error beside the
  2026-12-09 figures.
- `CHANGELOG.md` records the measurement under `[Unreleased]`.

## Capabilities

### New Capabilities

None: a measurement record update; `.openspec.yaml` sets `skip_specs: true`.

### Modified Capabilities

None.

## Impact

- `docs/research/capabilities/music-generation/ace-step-after-rebuild.md`
- `docs/reference/capabilities/music-generation.md`
- `CHANGELOG.md`

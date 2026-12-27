## Why

The speech-recognition reference page and the `[mlx-audio]` comment in `catalog/runtimes.toml`
say the 2026-12-09 check of 100 sentences with automatic language detection was not repeated on
mlx-audio 0.6.13. On 2026-12-27 it was run again on the same 100 FLEURS clips (host ticket 81983)
and wrote the same text as the 2026-12-17 check for all 100 clips in both models.

## What Changes

- A research page `docs/research/speech-recognition/2026-12-27-auto-language-on-mlx-audio-0-6-13.md`
  records the 0.6.13 automatic language detection check.
- The speech-recognition reference page, the two research indexes, the CHANGELOG and the
  `[mlx-audio]` runtime comment are updated to say the check was repeated and what it gave.

## Capabilities

### New Capabilities

None: a dated measurement record; `.openspec.yaml` sets `skip_specs: true`.

### Modified Capabilities

None.

## Impact

- `docs/research/speech-recognition/2026-12-27-auto-language-on-mlx-audio-0-6-13.md`, new
- `docs/research/speech-recognition/README.md`
- `docs/research/README.md`
- `docs/reference/capabilities/speech-recognition.md`
- `catalog/runtimes.toml` (comment only)
- `CHANGELOG.md`

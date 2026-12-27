## Why

The speech-recognition reference page and the `[mlx-audio]` comment in `catalog/runtimes.toml`
say that on mlx-audio 0.6.13 the five synthesized sentences under white noise were repeated but
the model-free `onsets` check was not run again. The `onsets` evaluation still reads the
2026-12-09 aligner output (`align_rescore.out`, written by a script that no longer exists), the
2026-12-17 speech left in `zh.wav`/`en.wav` and 2026-12-09 clip starts hard-coded, so it cannot
measure the current release. The 2026-12-23 synthetic run
kept only each sentence's first unit start, so the end of the last word has not been measured
since 2026-12-09.

## What Changes

- `align_eval.py` records each sentence's last unit and its end time, and saves its reports to
  `align_synthetic-<HHMMSS>.out` as the other alignment scripts do.
- `align_onsets.py` reads the newest `align_synthetic-*.out` and the speech of that run, and
  compares each sentence's aligner start and end with the acoustic onset and offset.
- `synthetic` is run on mlx-audio 0.6.13 in a host ticket and `onsets` after it; a research page
  `docs/research/speech-alignment/2026-12-27-onset-errors-on-mlx-audio-0-6-13.md` records the
  result.
- The speech-alignment and speech-recognition reference pages, the two research indexes, the
  `[mlx-audio]` runtime comment and the CHANGELOG are updated.

## Capabilities

### New Capabilities

None: a dated measurement record and changes to existing scripts; `.openspec.yaml` sets
`skip_specs: true`.

### Modified Capabilities

None.

## Impact

The `synthetic` and `onsets` evaluations of speech alignment; the evidence under
`build/evidence/align/`.

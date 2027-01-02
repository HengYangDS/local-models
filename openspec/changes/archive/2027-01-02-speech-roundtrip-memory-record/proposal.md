# Record the round-trip peak memory

## Why

`audio_eval.py` now writes a `memory` row, and the speech-synthesis reference page still gave
about 6.2 GB from the 2026-12-09 survey's summary table with no file under `build/evidence/tts/`
holding it. On 2027-01-02 `round-trip` and `clone-round-trip` were run again with the row.

## What Changes

- New research page with both tickets, the MLX and process peaks and the character error rates.
- The speech-synthesis reference page, the research index, the cloned-voice page and
  `CHANGELOG.md` point to it.

## Capabilities

### New Capabilities

None: a recorded measurement; `.openspec.yaml` sets `skip_specs: true`.

### Modified Capabilities

None.

## Impact

- `docs/research/capabilities/speech-synthesis/round-trip-peak-memory.md`
- `docs/research/capabilities/speech-synthesis/README.md`
- `docs/research/capabilities/speech-synthesis/cloned-voice-round-trip.md`
- `docs/reference/capabilities/speech-synthesis.md`
- `CHANGELOG.md`

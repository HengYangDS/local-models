# Record the cloned-voice round trip

## Why

`local-models eval speech-synthesis clone-round-trip` exists since the `--clone` change, and
`audio_eval.py` now passes the language name `chinese` instead of the ignored `zh`. On 2027-01-02
both `clone-round-trip` and `round-trip` were run, each in a host ticket.

## What Changes

- New research page with both tickets, the character error rates and the timings.
- The speech-synthesis reference page, the research index, the 2026-12-23 page and `CHANGELOG.md`
  point to it.

## Capabilities

### New Capabilities

None: a recorded measurement; `.openspec.yaml` sets `skip_specs: true`.

### Modified Capabilities

None.

## Impact

- `docs/research/capabilities/speech-synthesis/cloned-voice-round-trip.md`
- `docs/research/capabilities/speech-synthesis/README.md`
- `docs/research/capabilities/speech-synthesis/round-trip-on-mlx-audio-0-6-13.md`
- `docs/reference/capabilities/speech-synthesis.md`
- `CHANGELOG.md`

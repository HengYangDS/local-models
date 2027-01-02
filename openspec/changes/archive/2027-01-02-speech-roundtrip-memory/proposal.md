# Record peak memory in the speech-synthesis round trip

## Why

The speech-synthesis reference page gives a peak memory of about 6.2 GB from the 2026-12-09
survey's summary table, and says no file under `build/evidence/tts/` holds it. `audio_eval.py`
logs times and character error rate but no memory.

## What Changes

- `audio_eval.py` logs the MLX peak and the process peak RSS at the end of a run and writes a
  `memory` row.

## Capabilities

### New Capabilities

None: an evaluation option; `.openspec.yaml` sets `skip_specs: true`.

### Modified Capabilities

None.

## Impact

- `src/local_models/capabilities/speech_synthesis/scripts/audio_eval.py`
- `tests/capabilities/speech_synthesis/test_audio_eval.py`
- `CHANGELOG.md`

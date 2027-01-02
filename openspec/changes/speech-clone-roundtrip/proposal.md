# Measure a cloned-voice round trip

## Why

The speech-synthesis reference page says the model's cloning claim is its published capability,
used by filmkit, and that no clone quality was scored here. `audio_eval.py` reads five Chinese
sentences in the model's default voice and transcribes them back; it never passes a reference
clip.

## What Changes

- `local-models eval speech-synthesis clone-round-trip` runs the same five-sentence round trip
  with a cloned voice from a short FLEURS Chinese reference clip (new fixture under
  `fixtures/tts/`).
- `audio_eval.py` takes `--clone` and passes the model's language name `chinese` to the TTS
  call instead of `zh`, which it ignores.

## Capabilities

### New Capabilities

None: an evaluation option; `.openspec.yaml` sets `skip_specs: true`.

### Modified Capabilities

None.

## Impact

- `src/local_models/capabilities/speech_synthesis/scripts/audio_eval.py`
- `src/local_models/capabilities/speech_synthesis/__init__.py`
- `fixtures/tts/clone-reference.json`, `fixtures/tts/clone-reference.wav`
- `tests/capabilities/speech_synthesis/test_audio_eval.py`
- `CHANGELOG.md`

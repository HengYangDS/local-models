## Why

The speech-recognition reference page and the `[mlx-audio]` comment in `catalog/runtimes.toml`
say that on mlx-audio 0.6.13 the five synthesized sentences under white noise were not repeated,
and the model-free `onsets` check was not run again. That check has no declared evaluation: its audio came from the TTS
round trip and its noise mixes were made by an ad hoc step.

## What Changes

- A new speech-recognition evaluation, `synth-noise`, synthesizes the five sentences of the TTS
  round trip with `qwen3-tts-1-7b`, mixes white noise at 20, 10 and 5 dB by RMS, and transcribes
  the clean and noisy clips with `qwen3-asr-0-6b`, scoring character error rate per condition.
- The evaluation is run once on mlx-audio 0.6.13 under a host ticket; a research page
  `docs/research/speech-recognition/2026-12-27-synthesized-speech-under-white-noise-on-mlx-audio-0-6-13.md`
  records the result beside the 2026-12-09 table.
- The speech-recognition reference page, the two research indexes, the `[mlx-audio]` runtime
  comment and the CHANGELOG are updated.

## Capabilities

### New Capabilities

None: a dated measurement record and one evaluation on an existing script; `.openspec.yaml` sets
`skip_specs: true`.

### Modified Capabilities

None.

## Impact

- `src/local_models/capabilities/speech_recognition/scripts/asr_synth_noise.py`, new
- `src/local_models/capabilities/speech_recognition/__init__.py`
- `tests/capabilities/speech_recognition/test_asr_synth_noise.py`, new
- `docs/research/speech-recognition/2026-12-27-synthesized-speech-under-white-noise-on-mlx-audio-0-6-13.md`, new
- `docs/research/speech-recognition/README.md`
- `docs/research/README.md`
- `docs/reference/capabilities/speech-recognition.md`
- `catalog/runtimes.toml` (comment only)
- `CHANGELOG.md`

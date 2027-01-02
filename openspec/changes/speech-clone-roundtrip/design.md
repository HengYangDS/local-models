## Context

`audio_eval.py` loads the Qwen3-TTS base model and the Qwen3-ASR 0.6B model through mlx-audio,
reads five Chinese sentences, and writes TTS and ASR rows as it goes. mlx-audio's
`generate()` takes `ref_audio` and `ref_text` for in-context voice cloning from a short clip;
filmkit calls it that way.

## Goals / Non-Goals

**Goals:** measure whether the cloned voice still says the five sentences (ASR character error
rate), with the reference clipped from the FLEURS Chinese test split.

**Non-Goals:** speaker similarity; the default voice path (`round-trip`); a new voice.

## Decisions

- **A tracked fixture holds the reference:** `fixtures/tts/clone-reference.json` records the
  FLEURS clip id, text, duration, licence and sha256 of `fixtures/tts/clone-reference.wav`
  (the 4.02-second clip `12537777433733171491.wav`, 「然而在这方面，申根区有点像一个国家。」).
  The existing fixture test checks the digest.
- **`--clone` adds `ref_audio` and `ref_text` from the fixture to each `generate()` call.**
  The call passes `lang_code="chinese"`, the model's language name; `zh` was ignored and left
  the language to detection. Voice similarity is not scored, because no speaker verification
  model is on this host.

## Risks / Trade-offs

One reference clip of 4.02 seconds; five sentences; the published claim is a 3-second
reference, and this clip is slightly longer.

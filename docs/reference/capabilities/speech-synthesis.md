---
subject: local-models:reference:capability:speech-synthesis
role: reference
state: canonical
relations:
  derives_from: ../../../catalog/capabilities.toml
  informed_by:
    - ../../research/capabilities/speech-synthesis/original-tts-source-and-controls.md
    - ../../research/capabilities/speech-synthesis/tts-round-trip.md
    - ../../research/capabilities/speech-synthesis/round-trip-on-mlx-audio-0-6-13.md
---

# Speech synthesis

Read text aloud, optionally in a cloned voice. Status in the catalog: `chosen`; chosen `qwen3-tts-1-7b`; alternatives none. The catalog entry is `[speech-synthesis]` in [capabilities.toml](../../../catalog/capabilities.toml), and each model's source, revision and licence is its entry in [models.toml](../../../catalog/models.toml).

## Conclusion

`qwen3-tts-1-7b` reads text aloud at about twice real time or faster (real-time factor 0.49 to
0.52 on 2026-12-09; 0.44 to 0.58 and 0.26 to 0.32 in two runs on 2026-12-23, which does not
show a gain of the release) and clones a voice from a short sample. Transcribed back by
`qwen3-asr-0-6b`, five Chinese sentences came back at a 2.63% character error rate, the one
difference being a written form ("IP68" came back as 「I P 六十八」, the number in Chinese
numerals).

## Measured on this host

Two runs on mlx-audio 0.6.13 on 2026-12-23 gave the same character error rate as the first one
of 2026-12-09, from the same difference. Load 2.1 to 4.3 s; 1.2 to 3.1 s per sentence over the
three runs. The audio for a text is not the same from run to run. Samples in
`build/evidence/tts/`. The peak memory of about 6.2 GB comes from the 2026-12-09 survey's
summary table; no file under `tts/` holds it. The original `Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice`
(revision `0c0e3051…`) has its 13 source files verified; one load on 2026-10-12 stopped on a
resource guard before any waveform (`build/evidence/local-ai-evals/`).

## Run it

`local-models eval speech-synthesis round-trip` (ticket, mlx-audio); `clone-round-trip` (ticket,
mlx-audio) adds `--clone`, which speaks the same sentences in the voice of a 4.02-second FLEURS
Chinese reference clip.

## Limits and unproved

Five sentences in one voice. The cloning claim (a 3-second reference) is the model's published
capability, used by filmkit; no clone quality was scored here. The 2026-12-09 run used an
mlx-audio release before 0.6.12.

## Research

- [Original Qwen3-TTS-CustomVoice source, controls and one stopped load (2026-10-12)](../../research/capabilities/speech-synthesis/original-tts-source-and-controls.md)
- [TTS round trip with Qwen3 on mlx-audio (2026-12-09)](../../research/capabilities/speech-synthesis/tts-round-trip.md)
- [Speech synthesis round trip on mlx-audio 0.6.13 (2026-12-23)](../../research/capabilities/speech-synthesis/round-trip-on-mlx-audio-0-6-13.md)

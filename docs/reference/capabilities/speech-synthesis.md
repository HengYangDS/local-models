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
    - ../../research/capabilities/speech-synthesis/cloned-voice-round-trip.md
    - ../../research/capabilities/speech-synthesis/round-trip-peak-memory.md
---

# Speech synthesis

Read text aloud, optionally in a cloned voice. Status in the catalog: `chosen`; chosen `qwen3-tts-1-7b`; alternatives none. The catalog entry is `[speech-synthesis]` in [capabilities.toml](../../../catalog/capabilities.toml), and each model's source, revision and licence is its entry in [models.toml](../../../catalog/models.toml).

## Conclusion

`qwen3-tts-1-7b` reads text aloud and clones a voice from a short sample; its real-time factor
was 0.26 to 0.52 in the runs of December 2026 and 0.31 to 1.04 across the four runs of
2027-01-02. Transcribed back by
`qwen3-asr-0-6b`, five Chinese sentences came back at a 2.63% character error rate, the one
difference being a written form ("IP68" came back as 「I P 六十八」, the number in Chinese
numerals). With a voice cloned from a 4.02-second FLEURS Chinese clip the same five sentences
came back at 2.63% too, the one difference again 「IP68」 written with the number in Chinese
numerals.

## Measured on this host

Two runs on mlx-audio 0.6.13 on 2026-12-23 gave the same character error rate as the first one
of 2026-12-09, from the same difference. Load 2.1 to 4.3 s; 1.2 to 3.1 s per sentence over the
three runs. The audio for a text is not the same from run to run. Samples in
`build/evidence/tts/`. The peak memory of about 6.2 GB comes from the 2026-12-09 survey's
summary table; no file under `tts/` holds it. On 2027-01-02 the `memory` row gave an MLX peak of
8.08 GB and a process peak RSS of 3.33 GB for `round-trip` (ticket 26352), and 8.66 GB and
6.32 GB for `clone-round-trip` (ticket 27751); both values cover TTS and ASR in one process. The
original `Qwen/Qwen3-TTS-12Hz-1.7B-CustomVoice`
(revision `0c0e3051…`) has its 13 source files verified; one load on 2026-10-12 stopped on a
resource guard before any waveform (`build/evidence/local-ai-evals/`). On 2027-01-02
`clone-round-trip` (ticket 67418) and `round-trip` in the next ticket (70409), both with the
language name `chinese` now passed, gave the same 2.63% over 114 characters; the cloned voice made longer audio for each
sentence (4.16 to 5.92 s against 3.44 to 5.36 s) and had the higher real-time factor on each
(0.73 to 1.04 against 0.57 to 0.80). The repeat in tickets 26352 (default) and 27751 (cloned)
gave real-time factors of 0.53 to 0.85 and 0.31 to 0.44; across the four runs the load was 1.5
to 4.0 s and a sentence took 1.4 to 6.2 s.

## Run it

`local-models eval speech-synthesis round-trip` (ticket, mlx-audio); `clone-round-trip` (ticket,
mlx-audio) adds `--clone`, which speaks the same sentences in the voice of a 4.02-second FLEURS
Chinese reference clip.

## Limits and unproved

Five sentences; the default voice and one voice cloned from a 4.02-second FLEURS clip (the
published claim is a 3-second reference). Voice similarity to the reference was not scored: no
speaker verification model is on this host, and nobody listened. The 2026-12-09 run used an
mlx-audio release before 0.6.12; the runs before 2027-01-02 passed `zh`, which the model
ignores, and from 2027-01-02 the language name `chinese` is passed.

## Research

- [Original Qwen3-TTS-CustomVoice source, controls and one stopped load (2026-10-12)](../../research/capabilities/speech-synthesis/original-tts-source-and-controls.md)
- [TTS round trip with Qwen3 on mlx-audio (2026-12-09)](../../research/capabilities/speech-synthesis/tts-round-trip.md)
- [Speech synthesis round trip on mlx-audio 0.6.13 (2026-12-23)](../../research/capabilities/speech-synthesis/round-trip-on-mlx-audio-0-6-13.md)
- [Cloned-voice round trip with Qwen3-TTS (2027-01-02)](../../research/capabilities/speech-synthesis/cloned-voice-round-trip.md)
- [Round-trip peak memory (2027-01-02)](../../research/capabilities/speech-synthesis/round-trip-peak-memory.md)

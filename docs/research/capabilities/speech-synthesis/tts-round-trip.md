---
subject: local-models:research:speech-synthesis:tts-round-trip
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/speech-synthesis.md
---

# TTS round trip with Qwen3 on mlx-audio (2026-12-09)

This page records the 2026-12-09 round trip of Chinese speech through Qwen3 TTS and back through Qwen3 ASR on mlx-audio. It is translated from section 6 ("Audio and embedding measurements") of the 2026-12-09 measurement record, its first subsection, "Speech (mlx-audio, Qwen3 series)"; the Chinese original is in git history at `docs/records/2026-12-09-测量记录.md`.

Five Chinese sentences were synthesized with TTS and then transcribed back with ASR; the error rate is counted per character, with punctuation removed.

| Stage | Model                          | Time                                 | Real-time factor | Result                              |
| ----- | ------------------------------ | ------------------------------------ | ---------------- | ----------------------------------- |
| TTS   | Qwen3-TTS-12Hz-1.7B-Base (MLX) | load 4.3 s; 2.0–3.1 s per sentence   | RTF 0.49–0.52    | 25.8 s of audio for the 5 sentences |
| ASR   | Qwen3-ASR-0.6B (MLX)           | load 0.7 s; 0.17–0.25 s per sentence | RTF 0.03–0.04    | overall character error rate 2.63%  |

The only "error" was IP68 transcribed as "I P 六十八", a difference in writing style; the content was right. Sentence by sentence, 4 matched exactly. TTS runs at about twice real time (generating 1 second of audio takes 0.5 seconds); ASR runs at about 25–30 times real time. The synthesized samples are in `build/evidence/tts/before-20261223/`; the `eval_*.wav` in `build/evidence/tts/` are later runs'.

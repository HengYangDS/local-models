---
subject: local-models:reference:capability:speech-recognition
role: reference
state: canonical
relations:
  derives_from: ../../../catalog/capabilities.toml
  informed_by:
    - ../../research/capabilities/speech-recognition/original-asr-pilots.md
    - ../../research/capabilities/speech-recognition/chinese-asr.md
    - ../../research/capabilities/speech-recognition/chinese-asr-on-mlx-audio-0-6-13.md
    - ../../research/capabilities/speech-recognition/chinese-asr-under-noise-on-mlx-audio-0-6-13.md
    - ../../research/capabilities/speech-recognition/auto-language-on-mlx-audio-0-6-13.md
    - ../../research/capabilities/speech-recognition/synthesized-speech-under-white-noise-on-mlx-audio-0-6-13.md
---

# Speech recognition

Transcribe recorded speech to text. Status in the catalog: `chosen`; chosen `qwen3-asr-1-7b`; alternatives `qwen3-asr-0-6b`. The catalog entry is `[speech-recognition]` in [capabilities.toml](../../../catalog/capabilities.toml), and each model's source, revision and licence is its entry in [models.toml](../../../catalog/models.toml).

## Conclusion

`qwen3-asr-1-7b` transcribes on its own; filmkit's build pins `qwen3-asr-0-6b`, so both stay,
on purpose. On 1,309 real Chinese recordings the 1.7B has a character error rate of 6.37%
(5.45% with numbers normalised) against 6.82% (5.87%) for the 0.6B, at twice the memory
(5.52 GB against 2.8 GB peak) and about two-thirds the speed (29 against 45 times real time).
Measured on 2026-12-17 on mlx-audio 0.6.12; on 2026-12-23, on 0.6.13, both models wrote the same
text for every recording. The 2026-12-09 numbers, before script fixes and on 1,308 recordings,
were 6.33% (5.41%) and 6.78% (5.84%).

## Measured on this host

- Real noise at four signal-to-noise ratios, on 100 FLEURS sentences: down to 10 dB street
  recordings add about half to one point to the clean rate (6.20% to 7.37% for the 1.7B, 7.02%
  to 7.57% for the 0.6B); at 0 dB they give 11.3% and 12.8%. A real canteen crowd at 0 dB gives
  12.2% and 13.1%, lower than white noise at 0 dB (12.4% and 15.4%). Measured on 2026-12-17 on
  mlx-audio 0.6.12; on 0.6.13 (2026-12-23) both models wrote the same text for all 1,700 files.
  The 2026-12-09 cells were 5.96% and 6.79% clean, and 11.1% and 12.6% for the crowd at 0 dB.
- Automatic language detection on the first 100 FLEURS clips, language left to the model:
  7.02% (0.6B) and 6.28% (1.7B) on mlx-audio 0.6.13 (2026-12-27), the same text as the
  2026-12-17 check for 100 of 100 clips in both models; 97 of 100 exact strings (100/99 after
  normalisation) identical to the 0.6.13 Chinese-specified text. Evidence:
  `build/evidence/asr-zh/results/asr_zh-20261227-062907-*`.
- Five synthesized sentences under white noise at 20, 10 and 5 dB, 0.6B recognizer, on mlx-audio
  0.6.13 (2026-12-27): 2.63% clean and at 20 dB, 4.39% at 10 dB (two more character edits than clean), 2.63% at
  5 dB; the 2026-12-09 table had 2.63% at 10 dB and 4.39% at 5 dB. Evidence:
  `build/evidence/asr-zh/results/asr_synth_noise-20261227-091405.*`.
- Evidence: `build/evidence/asr-zh/` (results, logs, noise mixes).
- Two original checkpoints, `qwen3-asr-1-7b-original` and `nemotron-asr-streaming-0-6b`, failed small bilingual FLEURS pilots on Mandarin on 2026-10-12 (`build/evidence/local-ai-evals/`).

## Run it

`local-models eval speech-recognition cer`, `noise` and `synth-noise` (ticket, mlx-audio);
`cer-report`, `noise-report` and `numbers` read the saved results without a model.

## Limits and unproved

The corpus is read speech: long Wikipedia sentences (FLEURS) and short news-broadcast sentences
(AISHELL), not dialogue, telephone or meetings; the noise is mixed by RMS without room
reverberation. Live transcription is a separate capability, `streaming-speech-recognition`,
untested because no consumer needs it. The 2026-12-09 measurements used releases before
0.6.12; on mlx-audio 0.6.13 the clean, noise, automatic-language and five-sentence white-noise
checks were repeated, and the model-free `onsets` check was run again on 2026-12-27 with a new
synthetic alignment run.

## Research

- [Original ASR checkpoints: Qwen3-ASR-1.7B and Nemotron-3.5-ASR pilots (2026-10-12)](../../research/capabilities/speech-recognition/original-asr-pilots.md)
- [Chinese speech recognition with Qwen3-ASR (2026-12-09)](../../research/capabilities/speech-recognition/chinese-asr.md)
- [Chinese speech recognition on mlx-audio 0.6.13 (2026-12-23)](../../research/capabilities/speech-recognition/chinese-asr-on-mlx-audio-0-6-13.md)
- [Chinese speech recognition under noise on mlx-audio 0.6.13 (2026-12-23)](../../research/capabilities/speech-recognition/chinese-asr-under-noise-on-mlx-audio-0-6-13.md)
- [Automatic language detection on mlx-audio 0.6.13 (2026-12-27)](../../research/capabilities/speech-recognition/auto-language-on-mlx-audio-0-6-13.md)
- [Synthesized speech under white noise on mlx-audio 0.6.13 (2026-12-27)](../../research/capabilities/speech-recognition/synthesized-speech-under-white-noise-on-mlx-audio-0-6-13.md)

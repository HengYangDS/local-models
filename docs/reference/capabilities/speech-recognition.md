---
subject: local-models:reference:capability:speech-recognition
role: reference
state: canonical
relations:
  derives_from: ../../../catalog/capabilities.toml
  informed_by:
    - ../../research/speech-recognition/2026-10-12-original-asr-pilots.md
    - ../../research/speech-recognition/2026-12-09-chinese-asr.md
---

# Speech recognition

Transcribe recorded speech to text. Status in the catalog: `chosen`; chosen `qwen3-asr-1-7b`; alternatives `qwen3-asr-0-6b`. The catalog entry is `[speech-recognition]` in [capabilities.toml](../../../catalog/capabilities.toml), and each model's source, revision and licence is its entry in [models.toml](../../../catalog/models.toml).

## Conclusion

`qwen3-asr-1-7b` transcribes on its own; filmkit's build pins `qwen3-asr-0-6b`, so both stay,
on purpose. On 1,308 real Chinese recordings the 1.7B has a character error rate of 6.33%
(5.41% with numbers normalised) against 6.78% (5.84%) for the 0.6B, at twice the memory
(5.52 GB against 2.8 GB peak) and about half the speed (31 against 56 times real time).

## Measured on this host

- Real noise at four signal-to-noise ratios, on 100 FLEURS sentences: down to 10 dB street
  recordings add about one point to the clean rate (5.96% for the 1.7B, 6.79% for the 0.6B); at
  0 dB they give 11.1% and 10.6%. A real restaurant crowd at 0 dB gives 11.1% and 12.6%, no worse
  than white noise at 0 dB (12.7% and 14.8%).
- Evidence: `build/evidence/asr-zh/` (results, logs, noise mixes).
- Two original checkpoints, `qwen3-asr-1-7b-original` and `nemotron-asr-streaming-0-6b`, failed small bilingual FLEURS pilots on Mandarin on 2026-10-12 (`build/evidence/local-ai-evals/`).

## Run it

`local-models eval speech-recognition cer` and `noise` (ticket, mlx-audio); `cer-report`,
`noise-report` and `numbers` read the saved results without a model.

## Limits and unproved

The corpus is read speech: long Wikipedia sentences (FLEURS) and short news-broadcast sentences
(AISHELL), not dialogue, telephone or meetings; the noise is mixed by RMS without room reverberation. Live transcription is a
separate capability, `streaming-speech-recognition`, untested because no consumer needs it. The measurements used mlx-audio releases before 0.6.12, which this host now has.

## Research

- [2026-10-12-original-asr-pilots](../../research/speech-recognition/2026-10-12-original-asr-pilots.md)
- [2026-12-09-chinese-asr](../../research/speech-recognition/2026-12-09-chinese-asr.md)

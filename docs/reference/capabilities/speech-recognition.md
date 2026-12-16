---
subject: local-models:reference:capability:speech-recognition
role: reference
state: canonical
relations:
  derives_from: ../../../catalog/capabilities.toml
  informed_by:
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

- Real noise at four signal-to-noise ratios: street recordings barely change the rate; a
  real restaurant crowd at 0 dB gives 11.1% (1.7B) and 12.6% (0.6B), no worse than white
  noise at 0 dB (12.7% and 14.8%).
- Evidence: `build/evidence/asr-zh/` (results, logs, noise mixes).

## Run it

`local-models eval speech-recognition cer` and `noise` (ticket, mlx-audio); `cer-report`,
`noise-report` and `numbers` read the saved results without a model.

## Limits and unproved

The corpus is read-aloud Wikipedia sentences (FLEURS, AISHELL), not dialogue, telephone or
meetings; the noise is mixed by RMS without room reverberation. Live transcription is a
separate capability, `streaming-speech-recognition`, untested because no consumer needs it.

## Research

- [2026-12-09-chinese-asr](../../research/speech-recognition/2026-12-09-chinese-asr.md)

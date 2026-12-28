---
subject: local-models:reference:capability:audio-understanding
role: reference
state: canonical
relations:
  derives_from: ../../../catalog/capabilities.toml
  informed_by:
    - ../../research/capabilities/audio-understanding/2026-10-12-gemma-audio-candidate.md
    - ../../research/capabilities/audio-understanding/2026-12-09-qwen2-audio.md
    - ../../research/capabilities/audio-understanding/2026-12-23-qwen2-audio-on-mlx-audio-0-6-13.md
    - ../../research/capabilities/audio-understanding/2026-12-24-chinese-sound-questions-on-mlx-audio-0-6-13.md
    - ../../research/capabilities/audio-understanding/2026-12-24-emotion-with-options-in-another-order-and-in-chinese.md
---

# Audio understanding

Answer questions about sounds and speakers: environment, emotion. Status in the catalog: `chosen`; chosen `qwen2-audio-7b`; alternatives none. The catalog entry is `[audio-understanding]` in [capabilities.toml](../../../catalog/capabilities.toml), and each model's source, revision and licence is its entry in [models.toml](../../../catalog/models.toml).

## Conclusion

`qwen2-audio-7b` answers questions about sounds: 53.4% on 16 environment classes in English
and 51.9% with Chinese questions (chance 6.25%). It is not a transcriber (word error rate
10.87% on 73 clips; character error rate 6.41% after the "transcribed as" lead-in is
stripped, 8.16% raw, against 1.64% for `qwen3-asr-0-6b` on the same audio) and its emotion
answers are not labels: 54.2% in English, while in Chinese it answers "angry" to almost
everything. No consumer needs this capability today.

## Measured on this host

The three English tasks gave the same answers for all 585 clips on mlx-audio 0.6.13
(2026-12-23, `build/evidence/audio/audio_understanding-115021.out`) as on 0.6.12 (2026-12-17),
and so did the 320 clips asked in Chinese (2026-12-24,
`build/evidence/audio/audio_zh_sound-180731.out`). Loads in a few seconds, about 0.4 s per
5-second question, 6.84 to 6.94 GB peak memory in the two runs of the English tasks (5.12 GB in
the first). Behind Chinese speech the model named 10 of 72 backgrounds on 0.6.12 (2026-12-17)
and 6 on 0.6.13 (2026-12-24); the speech was synthesized anew, so the cause of the difference
is not known. Questions must put the options first and ask for one word. Evidence:
`build/evidence/audio/` (the files of the earlier runs; those of 2026-12-23 and 2026-12-24 are named on the research pages).

## Run it

`local-models eval audio-understanding tasks`, `emotion-control`, `emotion-zh`, `sound-zh`
(ticket, mlx-audio); `report` summarises saved runs.

## Limits and unproved

Its English emotion choice follows the order of the options; in Chinese it answers 「愤怒」
("anger") almost every time. One model only was measured. The first measurements used mlx-audio
releases before 0.6.12. The Chinese emotion set (2026-12-24, `build/evidence/audio/emotion_zh-022734.out`) and the control for the order of the options (`emotion_control-022125.out`) gave the same answers on 0.6.13 as before.

## Research

- [2026-10-12-gemma-audio-candidate](../../research/capabilities/audio-understanding/2026-10-12-gemma-audio-candidate.md)
- [2026-12-09-qwen2-audio](../../research/capabilities/audio-understanding/2026-12-09-qwen2-audio.md)
- [2026-12-23-qwen2-audio-on-mlx-audio-0-6-13](../../research/capabilities/audio-understanding/2026-12-23-qwen2-audio-on-mlx-audio-0-6-13.md)
- [2026-12-24-chinese-sound-questions-on-mlx-audio-0-6-13](../../research/capabilities/audio-understanding/2026-12-24-chinese-sound-questions-on-mlx-audio-0-6-13.md)
- [2026-12-24-emotion-with-options-in-another-order-and-in-chinese](../../research/capabilities/audio-understanding/2026-12-24-emotion-with-options-in-another-order-and-in-chinese.md)

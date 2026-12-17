---
subject: local-models:reference:capability:audio-understanding
role: reference
state: canonical
relations:
  derives_from: ../../../catalog/capabilities.toml
  informed_by:
    - ../../research/audio-understanding/2026-10-12-gemma-audio-candidate.md
    - ../../research/audio-understanding/2026-12-09-qwen2-audio.md
---

# Audio understanding

Answer questions about sounds and speakers: environment, emotion. Status in the catalog: `chosen`; chosen `qwen2-audio-7b`; alternatives none. The catalog entry is `[audio-understanding]` in [capabilities.toml](../../../catalog/capabilities.toml), and each model's source, revision and licence is its entry in [models.toml](../../../catalog/models.toml).

## Conclusion

`qwen2-audio-7b` answers questions about sounds: 53.7% on 16 environment classes in English
and 51.9% with Chinese questions (chance 6.25%). It is not a transcriber (9.6% character
error rate, six times `qwen3-asr-0-6b` on the same audio) and its emotion answers are not
labels: 54.2% in English, while in Chinese it answers "angry" to almost everything. No
consumer needs this capability today.

## Measured on this host

About 5 s to load, about 0.4 s per 5-second question, 5.12 GB resident. Questions must put
the options first and ask for one word. Evidence: `build/evidence/audio/`.

## Run it

`local-models eval audio-understanding tasks`, `emotion-control`, `emotion-zh`, `sound-zh`
(ticket, mlx-audio); `report` summarises saved runs.

## Limits and unproved

Its English emotion choice follows the order of the options; in Chinese it answers 「愤怒」
("anger") almost every time. One model only was measured. The measurements used mlx-audio releases before 0.6.12, which this host now has.

## Research

- [2026-10-12-gemma-audio-candidate](../../research/audio-understanding/2026-10-12-gemma-audio-candidate.md)
- [2026-12-09-qwen2-audio](../../research/audio-understanding/2026-12-09-qwen2-audio.md)

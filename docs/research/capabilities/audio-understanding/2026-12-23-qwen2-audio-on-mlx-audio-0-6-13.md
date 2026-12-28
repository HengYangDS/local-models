---
subject: local-models:research:audio-understanding:2026-12-23-qwen2-audio-on-mlx-audio-0-6-13
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/audio-understanding.md
---

# Audio understanding with Qwen2-Audio on mlx-audio 0.6.13 (2026-12-23)

The three English tasks were run again after mlx-audio was upgraded from 0.6.12 to 0.6.13. **Every
answer is the same as on 2026-12-17**, so the figures of that run hold on 0.6.13.

| Task                   | Clips | Clips with the same answers | Result, the same in both runs                              |
| ---------------------- | ----- | --------------------------- | ---------------------------------------------------------- |
| Environmental sound    | 320   | 320                         | 53.4% with the options given; 46.6% with an open question  |
| Emotion in the voice   | 192   | 192                         | 50.5% over eight emotions; 43.5% without the neutral clips |
| Transcription, English | 73    | 73                          | word error rate 10.87%                                     |

Each sound clip was asked both ways, and both answers are the same. The emotion score still cannot be
trusted as a measure of emotion, because the answers follow the order of the options
([2026-12-09 page](2026-12-09-qwen2-audio.md)).

A question took about 0.4 s for sound with the options given and for emotion, and 0.6 s for
transcription. The open question about sound was not timed. Peak memory was 6.84 GB.

## How it was run

`local-models eval audio-understanding tasks`, alone in its host ticket, admitted at 19:43:13 and
released at 19:50:22 (UTC+8). mlx-audio 0.6.13, mlx 0.32.5, transformers 5.27.0. The model is
Qwen2-Audio-7B-Instruct-4bit, read from `build/evidence/audio/models/`.

## Evidence

- `build/evidence/audio/audio_understanding-115021.out` against `audio_understanding-173550.out`; the
  ticket is in `build/evidence/audio/tickets-20261223/`.
- `build/evidence/ocr-audio-20261223/compare.out`, written by `compare.py` beside it.

## Unproved

The questions in Chinese, the Chinese emotion set and the control for the order of the options were
not run again. Their published figures are from 0.6.12 or earlier.

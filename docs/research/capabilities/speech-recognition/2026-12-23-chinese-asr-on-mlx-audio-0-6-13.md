---
subject: local-models:research:speech-recognition:2026-12-23-chinese-asr-on-mlx-audio-0-6-13
role: research
state: canonical
relations:
  informs: ../../../reference/capabilities/speech-recognition.md
---

# Chinese speech recognition on mlx-audio 0.6.13 (2026-12-23)

mlx-audio was upgraded from 0.6.12 to 0.6.13 on 2026-12-23. The recognition of real Chinese speech
was run again on the 1,309 recordings of the 2026-12-17 run. **Both models wrote the same text for
every recording**, so the error rates of that run hold on 0.6.13.

| Model | Recordings with the same text | Character error rate | Substituted / deleted / inserted | Peak memory |
| ----- | ----------------------------- | -------------------- | -------------------------------- | ----------- |
| 1.7B  | 1,309 of 1,309                | 6.37%                | 804 / 1,481 / 304                | 5.52 GB     |
| 0.6B  | 1,309 of 1,309                | 6.82%                | 966 / 1,482 / 324                | 2.80 GB     |

Each figure in the table is the same in both runs. The rates with numbers normalised, 5.45% and
5.87%, are computed from the same text and hold with it.

Generation took 410.7 s for the 1.7B and 255.8 s for the 0.6B, for 12,821 s of audio: 31 and 50 times
real time, against 29 and 45 on 2026-12-17. These are single observations from different days. For
32 seconds a synthesis run of the same session shared the GPU, and other sessions' work ran on the
host. They do not show that the release is faster.

## How it was run

`local-models eval speech-recognition cer`, alone in its host ticket, admitted at 18:54:20 and
released at 19:05:40 (UTC+8). mlx-audio 0.6.13, mlx 0.32.5, transformers 5.27.0. The models are
Qwen3-ASR-1.7B-bf16, from `build/evidence/asr-zh/models/`, and Qwen3-ASR-0.6B-bf16, from the film
tools' pinned copy `narration-recognizer`: the same folders as on 2026-12-17.

## Evidence

- `build/evidence/asr-zh/results/asr_zh-20261223-105421-*` and `asr_zh-20261217-160445-*`; the ticket
  is in `build/evidence/asr-zh/tickets-20261223/`.
- `build/evidence/speech-20261223/compare.out`, written by `compare_asr.py` beside it.

## Unproved

Recognition under noise was not run again, and neither was the pass that leaves the language to the
model. Their published figures are from 0.6.12 or earlier.
